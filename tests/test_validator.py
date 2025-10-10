from vyos_copilot.command_validator import validate_command


def test_create_vlan_valid():
    intent = {"action": "create_vlan", "target": None, "parameters": {"vlan_id": "100", "vlan_name": "office"}}
    ok, errors = validate_command(intent)
    assert ok and not errors


def test_create_vlan_invalid_id():
    intent = {"action": "create_vlan", "target": None, "parameters": {"vlan_id": "5000", "vlan_name": "office"}}
    ok, errors = validate_command(intent)
    assert not ok and any("ID VLAN" in e for e in errors)


def test_set_ip_invalid():
    intent = {"action": "set_ip_address", "target": {"interface_type": "ethernet", "interface_name": "eth0"}, "parameters": {"ip_address": "999.999.999.999/24"}}
    ok, errors = validate_command(intent)
    assert not ok and any("IP адрес" in e for e in errors)


def test_add_static_route_valid():
    intent = {"action": "add_static_route", "target": None, "parameters": {"network": "10.0.0.0/8", "gateway": "192.168.1.1"}}
    ok, errors = validate_command(intent)
    assert ok and not errors

