from vyos_copilot.orchestrator import generate_vyos_config


def test_orchestrator_create_vlan():
    intent = {"action": "create_vlan", "target": None, "parameters": {"vlan_id": "100", "vlan_name": "office"}}
    cmds = generate_vyos_config(intent)
    assert any("set interfaces vlan vlan100 vlan-id 100" in c for c in cmds)


def test_orchestrator_assign_iface_to_vlan():
    intent = {"action": "assign_interface_to_vlan", "target": {"interface_type": "ethernet", "interface_name": "eth1"}, "parameters": {"vlan_id": "100"}}
    cmds = generate_vyos_config(intent)
    assert any("set interfaces ethernet eth1 vif 100 vlan-id 100" in c for c in cmds)


def test_orchestrator_static_route():
    intent = {"action": "add_static_route", "target": None, "parameters": {"network": "10.0.0.0/8", "gateway": "192.168.1.1"}}
    cmds = generate_vyos_config(intent)
    assert any("set protocols static route 10.0.0.0/8 next-hop 192.168.1.1" in c for c in cmds)

