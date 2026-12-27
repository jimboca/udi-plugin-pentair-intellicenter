import asyncio
import logging
import queue
import sys
import time
from pathlib import Path
from threading import Event, Lock, Thread

import markdown2
from udi_interface import Custom, LOGGER, LOG_HANDLER, Node

from const import (
    BODY_TYPE,
    CONN_CONNECTED,
    CONN_CONNECTING,
    CONN_DISCONNECTED,
    CONN_FAILED,
    ERR_FAILED,
    ERR_OFFLINE,
    ERR_OK,
    NODE_ADD_GAP_SEC,
    PARAM_DEFAULTS,
    PLACEHOLDER_HOST,
    UOM_INDEX,
    UOM_RAW,
)
from intellicenter_client.bridge import IntelliCenterBridge
from intellicenter_client.mdns import (
    BONJOUR_WAIT_SEC,
    units_from_bonjour_payload,
    unwrap_services,
)
from node_funcs import as_bool, get_valid_node_address, get_valid_node_name
from nodes.factory import (
    circuit_objnam_for_body,
    is_skipped_panel_object,
    resolve_node_class,
)

mainloop = asyncio.new_event_loop()


class Controller(Node):
    def __init__(self, poly, primary, address, name):
        super().__init__(poly, primary, address, name)
        self.poly = poly
        self.hb = 0
        self.bridge = IntelliCenterBridge()
        self.connect_st = CONN_DISCONNECTED
        self.handler_params_st = None
        self.handler_add_node_done_st = False
        self.n_queue = []
        self.loop_thread = None
        self._update_queue = queue.SimpleQueue()
        self._known_objnams = set()
        self._pending_redispatch = set()
        self._discover_started = False
        self._node_by_objnam = {}
        self._body_by_circuit = {}
        self._bonjour_lock = Lock()
        self._bonjour_event = Event()
        self._bonjour_waiting = False
        self._bonjour_payload = None

        self.Params = Custom(poly, 'customparams')
        self.Notices = poly.Notices

        poly.subscribe(poly.START, self.handler_start, address)
        poly.subscribe(poly.POLL, self.handler_poll)
        poly.subscribe(poly.CUSTOMPARAMS, self.handler_custom_params)
        poly.subscribe(poly.LOGLEVEL, self.handler_log_level)
        poly.subscribe(poly.CONFIGDONE, self.handler_config_done)
        poly.subscribe(poly.ADDNODEDONE, self.handler_add_node_done)
        poly.subscribe(poly.DISCOVER, self.discover)
        poly.subscribe(poly.BONJOUR, self.handler_bonjour)

        self.bridge.set_on_updated(self._enqueue_updates)
        self.bridge.set_on_connection(self._enqueue_connection)

        self.Notices.clear()
        poly.ready()
        poly.addNode(self, conn_status='ST')

    def run_async(self, coro, timeout=30):
        self._ensure_loop_running()
        future = asyncio.run_coroutine_threadsafe(coro, mainloop)
        return future.result(timeout=timeout)

    def _ensure_loop_running(self):
        if self.loop_thread is not None and self.loop_thread.is_alive():
            return
        asyncio.set_event_loop(mainloop)
        try:
            mainloop.set_exception_handler(self._asyncio_exception_handler)
        except Exception as ex:
            LOGGER.debug('asyncio exception handler not installed: %s', ex)
        self.loop_thread = Thread(target=mainloop.run_forever, daemon=True)
        self.loop_thread.start()

    def _asyncio_exception_handler(self, loop, context):
        msg = context.get('message', 'asyncio error')
        exc = context.get('exception')
        if exc is not None:
            LOGGER.error('%s: %s', msg, exc, exc_info=exc)
        else:
            LOGGER.error('%s context=%s', msg, context)

    def handler_start(self):
        LOGGER.info('Started Pentair IntelliCenter NodeServer %s', self.poly.serverdata.get('version'))
        self._ensure_loop_running()
        self._load_config_doc()
        self.set_connect_st(CONN_DISCONNECTED)
        self.heartbeat(0)

    def _load_config_doc(self):
        configuration_help = Path(__file__).resolve().parent.parent / 'CONFIG.md'
        if configuration_help.is_file():
            try:
                self.poly.setCustomParamsDoc(
                    markdown2.markdown_path(
                        str(configuration_help),
                        extras=['tables', 'fenced-code-blocks'],
                    )
                )
            except Exception:
                LOGGER.exception('Failed to convert/set CONFIG.md as custom params doc')
        else:
            LOGGER.warning('CONFIG.md not found')

    def handler_config_done(self):
        self.poly.addLogLevel('DEBUG_MODULES', 9, 'Debug + Modules')

    def handler_log_level(self, level):
        if level['level'] < 10:
            LOG_HANDLER.set_basic_config(True, logging.DEBUG)
        else:
            LOG_HANDLER.set_basic_config(True, logging.WARNING)

    def handler_add_node_done(self, data):
        LOGGER.debug('add_node_done: %s', data)
        if data.get('address') == self.address:
            self._ensure_params_validated()
            if self.handler_params_st and self.connect():
                self.discover()
            self.handler_add_node_done_st = True
        if isinstance(data, dict) and data.get('address'):
            self._node_queue_pop(data['address'])

    def _node_queue_pop(self, address):
        if self.n_queue and self.n_queue[0] == address:
            self.n_queue.pop(0)

    def wait_for_node_done(self, address):
        self.n_queue.append(address)
        while address in self.n_queue:
            time.sleep(0.1)

    def handler_custom_params(self, data):
        LOGGER.debug('custom_params: %s', data)
        if data is None:
            data = {}
        self.Params.load(data)
        if self._seed_missing_params(data):
            return
        ok = self._validate_params()
        self.handler_params_st = ok
        if ok and self.handler_add_node_done_st:
            if self.connected:
                return
            if self.connect():
                self.discover()

    def _params_echoed(self):
        """PG3 echoes customparams after a set. eisy-ui acks and does not."""
        init = getattr(self.poly, 'pg3init', None) or {}
        return not bool(init.get('isEisyui'))

    def _seed_missing_params(self, data=None):
        """Fill missing defaults.

        On PG3, write one key and return True so the echo can re-enter.
        On eisy-ui there is no echo, so write every missing key and return
        False to continue validation in this same pass.
        """
        missing = []
        for param, default in PARAM_DEFAULTS.items():
            if isinstance(data, dict):
                if param not in data:
                    missing.append((param, default))
            elif self.Params.get(param) is None:
                missing.append((param, default))
        if not missing:
            return False
        if self._params_echoed():
            param, default = missing[0]
            self.Params[param] = default
            return True
        for param, default in missing:
            self.Params[param] = default
        return False

    def _node_display_name(self, pool_obj, objnam, change_names):
        objtype = getattr(pool_obj, 'objtype', None)
        if objtype == 'SYSTEM':
            prop = None
            try:
                prop = pool_obj['PROPNAME']
            except Exception:
                prop = None
            return prop or 'IntelliCenter System'
        if not change_names:
            return objnam
        sname = getattr(pool_obj, 'sname', None)
        if sname:
            return sname
        circuit = None
        try:
            circuit = pool_obj['CIRCUIT']
        except Exception:
            circuit = None
        if circuit:
            return f'{objnam} {circuit}'
        return objnam

    def _current_params(self):
        params = {}
        for param, default in PARAM_DEFAULTS.items():
            value = self.Params.get(param)
            params[param] = default if value is None else value
        return params

    def _validate_params(self):
        params = self._current_params()
        host = str(params.get('host', '')).strip()
        auto_discover = as_bool(params.get('auto_discover'))
        if not host or host == PLACEHOLDER_HOST:
            if not auto_discover:
                msg = (
                    'Set IntelliCenter host IP in Configuration, or enable auto_discover.'
                )
                LOGGER.error(msg)
                self.Notices['host'] = msg
                return False
        self.Notices.delete('host')
        return True

    def _ensure_params_validated(self):
        if self.handler_params_st is not None:
            return
        if self._seed_missing_params():
            return
        self.handler_params_st = self._validate_params()

    def set_connect_st(self, value):
        self.connect_st = value
        self.setDriver('ST', value, uom=UOM_INDEX, force=True)

    @property
    def connected(self):
        return self.connect_st == CONN_CONNECTED and self.bridge.connected

    def _enqueue_updates(self, updates):
        self._update_queue.put(('updates', updates))

    def _enqueue_connection(self, connected):
        self._update_queue.put(('connection', connected))

    def _drain_async_events(self):
        while True:
            try:
                kind, payload = self._update_queue.get_nowait()
            except queue.Empty:
                break
            if kind == 'updates':
                self._handle_updates(payload)
            elif kind == 'connection':
                self._handle_connection(payload)

    def _handle_connection(self, connected):
        if connected:
            self.set_connect_st(CONN_CONNECTED)
            self.setDriver('ERR', ERR_OK, uom=UOM_INDEX, force=True)
            self._detect_new_objects()
            for node in self.poly.nodes():
                if node.address != self.address and hasattr(node, 'mark_ok'):
                    node.mark_ok()
        else:
            self.set_connect_st(CONN_DISCONNECTED)
            self.setDriver('ERR', ERR_OFFLINE, uom=UOM_INDEX, force=True)
            for node in self.poly.nodes():
                if node.address != self.address and hasattr(node, 'mark_offline'):
                    node.mark_offline()

    def _handle_updates(self, updates):
        if not updates:
            return
        just_added = self._detect_new_objects_from_updates(updates)
        self._redispatch_backfilled(set(updates.keys()) - just_added)
        for objnam, attrs in updates.items():
            if attrs is None:
                continue
            node = (
                self._node_by_objnam.get(objnam)
                or self._body_by_circuit.get(objnam)
                or self.poly.getNode(get_valid_node_address(objnam))
            )
            if node is not None and hasattr(node, 'update_from_attrs'):
                node.update_from_attrs(attrs)

    def _detect_new_objects_from_updates(self, updates):
        if not self._discover_started:
            return set()
        new_objnams = {objnam for objnam in updates if objnam not in self._known_objnams}
        if new_objnams:
            self._add_objects_by_objnam(new_objnams)
        return new_objnams

    def _detect_new_objects(self):
        if self.bridge.model is None:
            return
        current = {obj.objnam for obj in self.bridge.model}
        new_objnams = current - self._known_objnams
        if new_objnams:
            self._add_objects_by_objnam(new_objnams)

    def _redispatch_backfilled(self, updated_objnams):
        if not self._pending_redispatch:
            return
        ready = self._pending_redispatch & updated_objnams
        if not ready:
            return
        self._pending_redispatch -= ready
        for objnam in ready:
            node = self._node_by_objnam.get(objnam)
            if node is not None and hasattr(node, 'refresh_from_object'):
                node.refresh_from_object(force=True)

    def _add_objects_by_objnam(self, objnams):
        if self.bridge.model is None:
            return
        enable_schedules = as_bool(self.Params.get('enable_schedules'))
        for objnam in sorted(objnams):
            pool_obj = self.bridge.model[objnam]
            if pool_obj is None:
                continue
            self._add_pool_object(pool_obj, enable_schedules)
        self._pending_redispatch.update(objnams)

    def handler_bonjour(self, payload):
        with self._bonjour_lock:
            if not self._bonjour_waiting:
                LOGGER.debug('BONJOUR reply ignored (no IntelliCenter browse in progress)')
                return
            self._bonjour_payload = payload
            self._bonjour_event.set()

    def _browse_bonjour(self, service_type):
        with self._bonjour_lock:
            self._bonjour_waiting = True
            self._bonjour_payload = None
            self._bonjour_event.clear()
        LOGGER.info(
            'Browsing _%s._tcp for IntelliCenter via Plugins (about 10 seconds)',
            service_type,
        )
        try:
            self.poly.bonjour(service_type, None, 'tcp')
        except Exception:
            LOGGER.exception('Plugins bonjour browse failed to start')
            with self._bonjour_lock:
                self._bonjour_waiting = False
            return None
        replied = self._bonjour_event.wait(BONJOUR_WAIT_SEC)
        with self._bonjour_lock:
            self._bonjour_waiting = False
            payload = self._bonjour_payload
        if not replied:
            LOGGER.warning('Plugins bonjour browse of _%s._tcp timed out', service_type)
            return None
        units = units_from_bonjour_payload(payload)
        if not units:
            LOGGER.info(
                'Plugins _%s._tcp browse found no IntelliCenter (%s service(s) total)',
                service_type,
                len(unwrap_services(payload)),
            )
            return None
        if len(units) > 1:
            LOGGER.info(
                'Found %s IntelliCenter advertisements; using %s at %s',
                len(units),
                units[0]['name'],
                units[0]['host'],
            )
        else:
            LOGGER.info('Discovered IntelliCenter %s at %s', units[0]['name'], units[0]['host'])
        return units[0]['host']

    def _discover_host_bonjour(self):
        # A 10s _http._tcp browse can miss the panel even when it is on the LAN.
        # Retry http once before falling back to _pentair._tcp.
        for service_type in ('http', 'http', 'pentair'):
            host = self._browse_bonjour(service_type)
            if host:
                return host
        return None

    def _resolve_host(self):
        params = self._current_params()
        host = str(params.get('host', '')).strip()
        discovered = False
        if (not host or host == PLACEHOLDER_HOST) and as_bool(params.get('auto_discover')):
            found = self._discover_host_bonjour()
            if found:
                host = found
                discovered = True
                if str(self.Params.get('host') or '').strip() != host:
                    self.Params['host'] = host
        if not host or host == PLACEHOLDER_HOST:
            raise ValueError('IntelliCenter host not configured and auto_discover found nothing')
        return host, discovered

    async def _async_connect(self, host):
        params = self._current_params()
        keepalive = int(params.get('keepalive_interval', 90))
        reconnect = int(params.get('reconnect_delay', 30))
        transport = str(params.get('transport', 'tcp')).lower()
        await self.bridge.start(
            host,
            transport=transport,
            keepalive_interval=keepalive,
            reconnect_delay=reconnect,
        )
        return host

    def connect(self):
        if self.handler_params_st is not True:
            self._ensure_params_validated()
            if self.handler_params_st is not True:
                LOGGER.error('Cannot connect until configuration is complete')
                return False
        if self.connect_st == CONN_CONNECTING:
            return False
        if self.connected:
            return True
        self.set_connect_st(CONN_CONNECTING)
        try:
            host, discovered = self._resolve_host()
            self.run_async(self._async_connect(host), timeout=60)
            self.set_connect_st(CONN_CONNECTED)
            self.setDriver('ERR', ERR_OK, uom=UOM_INDEX, force=True)
            self.Notices.delete('connect')
            ic = self.bridge.controller
            if ic and ic.system_info:
                sw = getattr(ic.system_info, 'sw_version', None) or 0
                self.setDriver('GV2', self._panel_version_major(sw), uom=UOM_RAW, force=True)
                LOGGER.info(
                    'Connected to IntelliCenter %s at %s',
                    getattr(ic.system_info, 'prop_name', host),
                    host,
                )
            return True
        except Exception as ex:
            msg, err_code = IntelliCenterBridge.map_exception(ex)
            self.set_connect_st(CONN_FAILED)
            self.setDriver('ERR', err_code, uom=UOM_INDEX, force=True)
            LOGGER.error(msg, exc_info=True)
            self.Notices['connect'] = msg
            return False

    def discover(self, command=None):
        if not self.connected or self.bridge.model is None:
            LOGGER.error('Cannot discover: not connected')
            return False
        try:
            enable_schedules = as_bool(self.Params.get('enable_schedules'))
            change_names = as_bool(self.Params.get('change_node_names', True), default=True)
            device_count = 0
            for pool_obj in self.bridge.model:
                if self._add_pool_object(pool_obj, enable_schedules, change_names):
                    device_count += 1
            self._bind_body_circuits()
            self._remove_skipped_nodes(enable_schedules)
            self._known_objnams = {obj.objnam for obj in self.bridge.model}
            self._discover_started = True
            self.setDriver('GV1', device_count, uom=UOM_RAW, force=True)
            LOGGER.info('Discovery complete: %s device node(s)', device_count)
            return True
        except Exception as ex:
            LOGGER.error('Discovery failed: %s', ex, exc_info=True)
            self.Notices['discover'] = f'Discovery failed: {ex}'
            return False

    def _add_pool_object(self, pool_obj, enable_schedules, change_names=True):
        node_class = resolve_node_class(pool_obj, enable_schedules=enable_schedules)
        if node_class is None:
            return False
        objnam = getattr(pool_obj, 'objnam', None)
        if not objnam:
            return False
        address = get_valid_node_address(objnam)
        existing = self.poly.getNode(address)
        if existing is not None:
            existing.pool_obj = pool_obj
            self._attach_body_circuit(existing, pool_obj)
            if hasattr(existing, 'refresh_from_object'):
                existing.refresh_from_object(force=True)
            self._node_by_objnam[objnam] = existing
            self._known_objnams.add(objnam)
            return True
        name = get_valid_node_name(self._node_display_name(pool_obj, objnam, change_names))
        node = node_class(self, self.address, address, name, pool_obj)
        self._attach_body_circuit(node, pool_obj)
        self.poly.addNode(node)
        self.wait_for_node_done(address)
        time.sleep(NODE_ADD_GAP_SEC)
        self._node_by_objnam[objnam] = node
        self._known_objnams.add(objnam)
        return True

    def _attach_body_circuit(self, node, pool_obj):
        if getattr(node, 'id', None) != 'icbody' or self.bridge.model is None:
            return
        circuit = circuit_objnam_for_body(self.bridge.model, pool_obj)
        node.circuit_objnam = circuit
        if circuit:
            self._body_by_circuit[circuit] = node

    def _bind_body_circuits(self):
        if self.bridge.model is None:
            return
        self._body_by_circuit = {}
        for pool_obj in self.bridge.model:
            if getattr(pool_obj, 'objtype', None) != BODY_TYPE:
                continue
            node = self._node_by_objnam.get(pool_obj.objnam)
            if node is not None:
                self._attach_body_circuit(node, pool_obj)

    def _remove_skipped_nodes(self, enable_schedules):
        if self.bridge.model is None:
            return
        for pool_obj in self.bridge.model:
            if resolve_node_class(pool_obj, enable_schedules=enable_schedules) is not None:
                continue
            if not is_skipped_panel_object(pool_obj):
                continue
            objnam = getattr(pool_obj, 'objnam', None)
            if not objnam:
                continue
            address = get_valid_node_address(objnam)
            if address == self.address:
                continue
            LOGGER.info(
                'Removing unused panel node %s (%s)',
                address,
                getattr(pool_obj, 'sname', None) or objnam,
            )
            self.poly.delNode(address)
            time.sleep(NODE_ADD_GAP_SEC)

    def handler_poll(self, polltype):
        self._drain_async_events()
        if not self.handler_add_node_done_st:
            return
        if polltype == 'longPoll':
            self.heartbeat()
            if self.connect_st in (CONN_FAILED, CONN_DISCONNECTED):
                if self.connect():
                    self.discover()
        elif polltype == 'shortPoll':
            self._drain_async_events()
            if self.connect_st in (CONN_FAILED, CONN_DISCONNECTED):
                if self.connect():
                    self.discover()

    @staticmethod
    def _panel_version_major(sw):
        text = str(sw or '')
        digits = []
        started = False
        for ch in text:
            if ch.isdigit():
                digits.append(ch)
                started = True
            elif started:
                break
        return int(''.join(digits) or 0)

    def heartbeat(self, init=False):
        if init is not False:
            self.hb = init
        if self.hb == 0:
            self.reportCmd('DON', 2)
            self.hb = 1
        else:
            self.reportCmd('DOF', 2)
            self.hb = 0

    def query(self, command=None):
        self.reportDrivers()
        self.discover()

    id = 'controller'
    commands = {
        'QUERY': query,
        'DISCOVER': discover,
    }
    drivers = [
        {'driver': 'ST', 'value': CONN_DISCONNECTED, 'uom': UOM_INDEX},
        {'driver': 'GV1', 'value': 0, 'uom': UOM_RAW},
        {'driver': 'GV2', 'value': 0, 'uom': UOM_RAW},
        {'driver': 'ERR', 'value': ERR_OK, 'uom': UOM_INDEX},
    ]
