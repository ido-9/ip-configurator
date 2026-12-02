"""Interactive IPv4 configuration for Windows. Run as administrator."""
import ctypes
import ipaddress
import json
import subprocess
import sys


def run_command(command):
    # Stop on command failure; never execute user input through a shell.
    subprocess.run(command, check=True)


def read_value(prompt):
    value = input(prompt).strip()
    if value.lower() == 'cancel':
        raise InterruptedError('Operation cancelled.')
    return value


def ask_valid(prompt, validator):
    # Retry only the invalid field, preserving earlier valid answers.
    while True:
        try:
            return validator(read_value(prompt))
        except ValueError as error:
            print('Input error:', error)


def valid_ipv4(value):
    try:
        address = ipaddress.IPv4Address(value)
    except ipaddress.AddressValueError:
        raise ValueError('Enter an IPv4 address such as 192.168.179.10.') from None
    if (address.is_unspecified or address.is_loopback or address.is_multicast
            or int(address) == 4294967295):
        raise ValueError('This address cannot be used here.')
    return str(address)


def valid_mask(value):
    try:
        # Accept a dotted decimal netmask or a prefix from 0 to 30.
        if '.' in value:
            ipaddress.IPv4Address(value)
            if value != '0.0.0.0' and not value.startswith('255.'):
                raise ValueError
        network = ipaddress.IPv4Network('0.0.0.0/' + value)
        if network.prefixlen > 30:
            raise ValueError
    except ValueError:
        raise ValueError('Use a valid subnet mask or prefix from 0 to 30.') from None
    return network.netmask


def usable_host(address, network):
    return address in network and address not in (
        network.network_address, network.broadcast_address)


def get_adapters():
    # Serialize real adapter names instead of parsing a localized text table.
    script = (
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
        "$ErrorActionPreference = 'Stop'; "
        "ConvertTo-Json -InputObject @(Get-NetAdapter | "
        "Select-Object Name, Status) -Compress"
    )
    result = subprocess.run(
        ['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
        check=True, capture_output=True, encoding='utf-8', errors='replace',
    )
    return json.loads(result.stdout.lstrip('\ufeff'))


def select_adapter():
    adapters = get_adapters()
    if not adapters:
        raise OSError('No network adapters found.')
    print('\nAvailable adapters:')
    for adapter in adapters:
        print(f"  {adapter['Name']} ({adapter['Status']})")

    def validate(value):
        for adapter in adapters:
            if value.casefold() == adapter['Name'].casefold():
                return adapter['Name']
        raise ValueError('Enter an adapter name from the list.')

    return ask_valid('Enter the exact adapter name: ', validate)


def confirm():
    # Invalid answers must not silently count as acceptance or rejection.
    while True:
        answer = read_value('Apply changes? Enter YES or NO: ').upper()
        if answer == 'YES':
            return True
        if answer == 'NO':
            print('Cancelled.')
            return False
        print('Enter YES, NO, or cancel.')


def set_static_ip():
    adapter = select_adapter()
    ip = ask_valid('IPv4 address: ', valid_ipv4)

    def check_mask(value):
        mask = valid_mask(value)
        network = ipaddress.IPv4Interface(f'{ip}/{mask}').network
        if not usable_host(ipaddress.IPv4Address(ip), network):
            raise ValueError('This mask makes the IP a network or broadcast address. '
                             'Enter another mask, or cancel and change the IP.')
        return str(mask)

    mask = ask_valid('Subnet mask (e.g. 255.255.255.0 or 24): ', check_mask)
    network = ipaddress.IPv4Interface(f'{ip}/{mask}').network

    def check_gateway(value):
        if not value:
            return ''
        gateway = valid_ipv4(value)
        if gateway == ip or not usable_host(ipaddress.IPv4Address(gateway), network):
            raise ValueError('Gateway must be another host in the same subnet.')
        return gateway

    gateway = ask_valid('Default gateway (blank for none): ', check_gateway)
    dns = ask_valid('DNS server: ', valid_ipv4)
    print('\nSettings to apply:')
    print('Adapter:', adapter)
    print('IPv4 address:', ip)
    print('Subnet mask:', mask)
    print('Default gateway:', gateway or 'None')
    print('DNS server:', dns)
    print('Your network connection may be interrupted.')
    if not confirm():
        return

    # Changes are sequential and are not automatically rolled back on failure.
    run_command([
        'netsh', 'interface', 'ipv4', 'set', 'address', f'name={adapter}',
        'source=static', f'address={ip}', f'mask={mask}',
        f"gateway={gateway or 'none'}",
    ])
    run_command([
        'netsh', 'interface', 'ipv4', 'set', 'dnsservers', f'name={adapter}',
        'source=static', f'address={dns}', 'validate=no',
    ])
    print('Commands completed. Select option 1 to verify the configuration.')


def enable_dhcp():
    adapter = select_adapter()
    print('Adapter:', adapter)
    print('IP and DNS settings will be obtained automatically.')
    print('A DHCP server must be available. Your connection may be interrupted.')
    if not confirm():
        return
    run_command([
        'netsh', 'interface', 'ipv4', 'set', 'address',
        f'name={adapter}', 'source=dhcp',
    ])
    run_command([
        'netsh', 'interface', 'ipv4', 'set', 'dnsservers',
        f'name={adapter}', 'source=dhcp',
    ])
    print('Commands completed. Select option 1 to verify the configuration.')


def main():
    if sys.platform != 'win32':
        print('This program supports Windows only.')
        return
    if not ctypes.windll.shell32.IsUserAnAdmin():
        print('Run PowerShell as administrator.')
        return

    while True:
        print('\n--- Network Configuration Tool ---')
        print('1. Show network configuration')
        print('2. Set static IPv4 and DNS')
        print('3. Enable DHCP')
        print('0. Exit')
        print('Type cancel at any input to return to this menu.')
        try:
            choice = read_value('Select an option: ')
            if choice == '0':
                break
            if choice == '1':
                run_command(['ipconfig', '/all'])
            elif choice == '2':
                set_static_ip()
            elif choice == '3':
                enable_dhcp()
            else:
                print('Invalid option. Enter 0, 1, 2, or 3.')
        except InterruptedError:
            print('Operation cancelled.')
        except subprocess.CalledProcessError as error:
            print('A Windows command failed. Exit code:', error.returncode)
            if error.stderr:
                print(error.stderr)
            print('If changes had started, some settings may already be changed. '
                  'Select option 1 to inspect them.')
        except (OSError, ValueError) as error:
            print('Unable to complete operation:', error)


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nProgram interrupted. If changes had started, check ipconfig /all.')
