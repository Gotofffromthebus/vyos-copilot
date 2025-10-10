# Файл: vyos_copilot/command_validator.py (Валидатор команд)
import re
import ipaddress
from typing import Dict, List, Tuple, Optional

class CommandValidator:
    """Валидатор для проверки корректности команд перед выполнением"""
    
    def __init__(self):
        self.validation_rules = {
            "interface_name": r"^[a-zA-Z]+[0-9]+$",  # eth0, eth1, etc.
            "vlan_id": r"^[1-9][0-9]{0,3}$",  # 1-4094
            "ip_address": r"^(\d{1,3}\.){3}\d{1,3}(\/\d{1,2})?$",  # IP with optional CIDR
            "hostname": r"^[a-zA-Z0-9][a-zA-Z0-9\-]*[a-zA-Z0-9]$",  # Valid hostname
            "port": r"^[1-9][0-9]{0,4}$",  # 1-65535
            "protocol": r"^(tcp|udp|icmp|any)$"  # Valid protocols
        }
    
    def validate_intent(self, intent_json: Dict) -> Tuple[bool, List[str]]:
        """
        Валидирует intent JSON и возвращает (is_valid, error_messages)
        """
        errors = []
        
        if not isinstance(intent_json, dict):
            errors.append("Intent должен быть словарем")
            return False, errors
        
        action = intent_json.get("action")
        if not action:
            errors.append("Отсутствует поле 'action'")
            return False, errors
        
        # Валидация в зависимости от типа действия
        if action.startswith("set_"):
            errors.extend(self._validate_set_command(intent_json))
        elif action.startswith("show_"):
            errors.extend(self._validate_show_command(intent_json))
        elif action.startswith("create_"):
            errors.extend(self._validate_create_command(intent_json))
        elif action.startswith("configure_"):
            errors.extend(self._validate_configure_command(intent_json))
        elif action.startswith("add_"):
            errors.extend(self._validate_add_command(intent_json))
        else:
            errors.append(f"Неизвестный тип действия: {action}")
        
        return len(errors) == 0, errors
    
    def _validate_set_command(self, intent_json: Dict) -> List[str]:
        """Валидация set команд"""
        errors = []
        action = intent_json.get("action")
        target = intent_json.get("target", {})
        parameters = intent_json.get("parameters", {})
        
        if action == "set_description":
            errors.extend(self._validate_interface_target(target))
            if not parameters.get("description"):
                errors.append("Отсутствует описание интерфейса")
                
        elif action == "set_hostname":
            hostname = parameters.get("hostname")
            if not hostname:
                errors.append("Отсутствует имя хоста")
            elif not self._validate_pattern("hostname", hostname):
                errors.append(f"Некорректное имя хоста: {hostname}")
                
        elif action == "set_ip_address":
            errors.extend(self._validate_interface_target(target))
            ip = parameters.get("ip_address")
            if not ip:
                errors.append("Отсутствует IP адрес")
            elif not self._validate_ip_address(ip):
                errors.append(f"Некорректный IP адрес: {ip}")
        
        return errors
    
    def _validate_show_command(self, intent_json: Dict) -> List[str]:
        """Валидация show команд"""
        errors = []
        action = intent_json.get("action")
        
        valid_show_commands = [
            "show_interfaces", "show_hostname", "show_vlans", 
            "show_routes", "show_firewall_rules", "show_dhcp_status"
        ]
        
        if action not in valid_show_commands:
            errors.append(f"Неподдерживаемая show команда: {action}")
        
        return errors
    
    def _validate_create_command(self, intent_json: Dict) -> List[str]:
        """Валидация create команд"""
        errors = []
        action = intent_json.get("action")
        parameters = intent_json.get("parameters", {})
        
        if action == "create_vlan":
            vlan_id = parameters.get("vlan_id")
            vlan_name = parameters.get("vlan_name")
            
            if not vlan_id:
                errors.append("Отсутствует ID VLAN")
            elif not self._validate_pattern("vlan_id", vlan_id):
                errors.append(f"Некорректный ID VLAN: {vlan_id}")
            elif not (1 <= int(vlan_id) <= 4094):
                errors.append(f"ID VLAN должен быть в диапазоне 1-4094: {vlan_id}")
                
            if not vlan_name:
                errors.append("Отсутствует имя VLAN")
                
        elif action == "create_firewall_rule":
            rule_name = parameters.get("rule_name")
            port = parameters.get("port")
            protocol = parameters.get("protocol", "tcp")
            
            if not rule_name:
                errors.append("Отсутствует имя правила firewall")
                
            if port and not self._validate_pattern("port", port):
                errors.append(f"Некорректный порт: {port}")
                
            if not self._validate_pattern("protocol", protocol):
                errors.append(f"Некорректный протокол: {protocol}")
        
        return errors
    
    def _validate_configure_command(self, intent_json: Dict) -> List[str]:
        """Валидация configure команд"""
        errors = []
        action = intent_json.get("action")
        parameters = intent_json.get("parameters", {})
        
        if action == "configure_dhcp_server":
            network = parameters.get("network")
            range_start = parameters.get("range_start")
            range_end = parameters.get("range_end")
            gateway = parameters.get("gateway")
            
            if not network:
                errors.append("Отсутствует сеть для DHCP")
            elif not self._validate_ip_address(network):
                errors.append(f"Некорректная сеть: {network}")
                
            if not range_start:
                errors.append("Отсутствует начальный IP диапазона")
            elif not self._validate_ip_address(range_start):
                errors.append(f"Некорректный начальный IP: {range_start}")
                
            if not range_end:
                errors.append("Отсутствует конечный IP диапазона")
            elif not self._validate_ip_address(range_end):
                errors.append(f"Некорректный конечный IP: {range_end}")
                
            if not gateway:
                errors.append("Отсутствует шлюз")
            elif not self._validate_ip_address(gateway):
                errors.append(f"Некорректный шлюз: {gateway}")
        
        return errors
    
    def _validate_add_command(self, intent_json: Dict) -> List[str]:
        """Валидация add команд"""
        errors = []
        action = intent_json.get("action")
        parameters = intent_json.get("parameters", {})
        
        if action == "add_static_route":
            network = parameters.get("network")
            gateway = parameters.get("gateway")
            
            if not network:
                errors.append("Отсутствует сеть для маршрута")
            elif not self._validate_ip_address(network):
                errors.append(f"Некорректная сеть: {network}")
                
            if not gateway:
                errors.append("Отсутствует шлюз")
            elif not self._validate_ip_address(gateway):
                errors.append(f"Некорректный шлюз: {gateway}")
        
        elif action == "set_default_gateway":
            gateway = parameters.get("gateway")
            if not gateway:
                errors.append("Отсутствует шлюз по умолчанию")
            elif not self._validate_ip_address(gateway):
                errors.append(f"Некорректный шлюз: {gateway}")
        
        return errors
    
    def _validate_interface_target(self, target: Dict) -> List[str]:
        """Валидация target с интерфейсом"""
        errors = []
        
        if not isinstance(target, dict):
            errors.append("Target должен быть словарем")
            return errors
        
        interface_type = target.get("interface_type")
        interface_name = target.get("interface_name")
        
        if not interface_type:
            errors.append("Отсутствует тип интерфейса")
        elif interface_type not in ["ethernet", "vlan", "bridge"]:
            errors.append(f"Неподдерживаемый тип интерфейса: {interface_type}")
        
        if not interface_name:
            errors.append("Отсутствует имя интерфейса")
        elif not self._validate_pattern("interface_name", interface_name):
            errors.append(f"Некорректное имя интерфейса: {interface_name}")
        
        return errors
    
    def _validate_pattern(self, pattern_name: str, value: str) -> bool:
        """Валидация по регулярному выражению"""
        if pattern_name not in self.validation_rules:
            return True
        
        pattern = self.validation_rules[pattern_name]
        return bool(re.match(pattern, str(value)))
    
    def _validate_ip_address(self, ip_str: str) -> bool:
        """Валидация IP адреса или сети"""
        try:
            ipaddress.ip_network(ip_str, strict=False)
            return True
        except ValueError:
            return False

# Глобальный экземпляр валидатора
validator = CommandValidator()

def validate_command(intent_json: Dict) -> Tuple[bool, List[str]]:
    """
    Удобная функция для валидации команды
    Возвращает (is_valid, error_messages)
    """
    return validator.validate_intent(intent_json)
