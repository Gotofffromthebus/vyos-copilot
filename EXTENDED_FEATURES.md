# Расширенный функционал vios_copilot

## 🚀 Новые возможности

### **Поддерживаемые команды: 14 (было 4)**

#### **1. Базовые операции интерфейсов**
- `set_description` - установка описания интерфейса
- `set_hostname` - изменение имени устройства  
- `set_ip_address` - назначение IP адреса
- `show_interfaces` - просмотр интерфейсов
- `show_hostname` - текущее имя устройства

#### **2. VLAN Management**
- `create_vlan` - создание VLAN с именем
- `assign_interface_to_vlan` - назначение интерфейса в VLAN
- `show_vlans` - просмотр VLAN'ов

#### **3. Routing**
- `add_static_route` - добавление статического маршрута
- `set_default_gateway` - установка шлюза по умолчанию
- `show_routes` - просмотр таблицы маршрутизации

#### **4. Firewall**
- `create_firewall_rule` - создание правила firewall
- `show_firewall_rules` - просмотр правил firewall

#### **5. DHCP**
- `configure_dhcp_server` - настройка DHCP сервера
- `show_dhcp_status` - статус DHCP сервера

## 🔍 Валидация команд

Добавлен модуль `command_validator.py` с проверкой:
- **IP адресов** и сетей (CIDR)
- **VLAN ID** (1-4094)
- **Имен интерфейсов** (eth0, eth1, etc.)
- **Портов** (1-65535)
- **Протоколов** (tcp, udp, icmp, any)
- **Имен хостов** (RFC-совместимые)

## 📝 Примеры команд

### Создание VLAN
```
vyos-ai> create vlan 100 with name office
vyos-ai> assign interface eth1 to vlan 100
```

### Настройка маршрутизации
```
vyos-ai> add static route to 10.0.0.0/8 via 192.168.1.1
vyos-ai> set default gateway to 192.168.1.1
```

### Firewall правила
```
vyos-ai> create firewall rule to block port 22
vyos-ai> create firewall rule to allow port 80
```

### DHCP сервер
```
vyos-ai> configure dhcp server for network 192.168.1.0/24 with range 192.168.1.100-200
```

## 🛡️ Безопасность

- **Валидация** всех параметров перед выполнением
- **Подтверждение** изменений конфигурации
- **Транзакционная модель** VyOS (configure → commit → save)
- **Детальное логирование** всех операций

## 🔧 Техническая информация

### Архитектура
- **Orchestrator** - генерация команд VyOS
- **AI Brain** - распознавание намерений с 14 примерами
- **Executor** - выполнение команд через Netmiko
- **Validator** - проверка корректности параметров

### Новые файлы
- `vyos_copilot/command_validator.py` - валидатор команд
- `test_commands.txt` - примеры для тестирования

### Измененные файлы
- `orchestrator.py` - добавлены новые команды
- `ai_brain.py` - расширены примеры обучения
- `executor.py` - добавлены show команды
- `main.py` - интегрирована валидация
