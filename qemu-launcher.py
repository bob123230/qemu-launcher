import os
import subprocess
def main():
    print("QEMU启动器")
    while True:
        if not os.path.exists('vmlist'):
            with open('vmlist', 'w') as f:
                f.write("[]")
        print("""
[1]创建虚拟机
[2]启动虚拟机
[3]删除虚拟机
[4]修改虚拟机配置
""")
        choice = input("请选择操作: ")
        if choice == '1':
            configure = {}
            configure['name'] = input("请输入虚拟机名称: ")
            configure['cpu'] = input("请输入CPU数量: ")
            configure['memory'] = input("请输入内存大小(MB): ")
            configure['iso'] = input("请输入ISO文件路径 (可选，留空则不挂载): ")
            disk = input("请输入磁盘大小(GB): ")
            subprocess.run(['qemu-img', 'create', '-f', 'raw', f"{configure['name']}.raw", f"{disk}G"])
            kvm = True if input("是否启用KVM加速? (y/n): ") == 'y' else False
            configure['kvm'] = kvm
            kvm = True if input("是否启用EFI，如果安装了OVMF? (y/n): ") == 'y' else False
            configure['efi'] = kvm
            with open(f"{configure['name']}conf", 'w') as f:
                for key, value in configure.items():
                    f.write(f"{key}={value}\n")
            print(f"虚拟机 {configure['name']} 创建成功!")
            with open('vmlist', 'r') as f:
                vmlist = eval(f.read())
            vmlist.append(configure['name'])
            with open('vmlist', 'w') as f:
                f.write(str(vmlist))
        elif choice == '2':
            with open('vmlist', 'r') as f:
                vmlist = eval(f.read())
            if not vmlist:
                print("没有可用的虚拟机.")
                continue
            print("可用的虚拟机:")
            for i, vm in enumerate(vmlist):
                print(f"[{i}] {vm}")
            vm_index = int(input("请选择要启动的虚拟机编号: "))
            if 0 <= vm_index < len(vmlist):
                launch_vm(vmlist[vm_index])
            else:
                print("无效的选择.")
        elif choice == '3':
            with open('vmlist', 'r') as f:
                vmlist = eval(f.read())
            if not vmlist:
                print("没有可用的虚拟机.")
                continue
            print("可用的虚拟机:")
            for i, vm in enumerate(vmlist):
                print(f"[{i}] {vm}")
            vm_index = int(input("请选择要删除的虚拟机编号: "))
            if 0 <= vm_index < len(vmlist):
                vm_name = vmlist[vm_index]
                os.remove(f"{vm_name}.raw")
                os.remove(f"{vm_name}conf")
                vmlist.pop(vm_index)
                with open('vmlist', 'w') as f:
                    f.write(str(vmlist))
                print(f"虚拟机 {vm_name} 删除成功!")
            else:
                print("无效的选择.")
        elif choice == '4':
            with open('vmlist', 'r') as f:
                vmlist = eval(f.read())
            if not vmlist:
                print("没有可用的虚拟机.")
                continue
            print("可用的虚拟机:")
            for i, vm in enumerate(vmlist):
                print(f"[{i}] {vm}")
            vm_index = int(input("请选择要修改配置的虚拟机编号: "))
            if 0 <= vm_index < len(vmlist):
                vm_name = vmlist[vm_index]
                configure = {}
                with open(f"{vm_name}conf", 'r') as f:
                    for line in f:
                        key, value = line.strip().split('=')
                        configure[key] = value
                print("当前配置:")
                for key, value in configure.items():
                    print(f"{key}: {value}")
                key_to_modify = input("请输入要修改的配置项 (cpu/memory/kvm/efi): ")
                if key_to_modify in configure:
                    new_value = input(f"请输入新的值 ({key_to_modify}): ")
                    configure[key_to_modify] = new_value
                    with open(f"{vm_name}conf", 'w') as f:
                        for key, value in configure.items():
                            f.write(f"{key}={value}\n")
                    print(f"虚拟机 {vm_name} 配置修改成功!")
                else:
                    print("无效的配置项.")
            else:
                print("无效的选择.")


def launch_vm(vm_name):
    configure = {}
    with open(f"{vm_name}conf", 'r') as f:
        for line in f:
            key, value = line.strip().split('=')
            configure[key] = value
    cmd = ['qemu-system-x86_64', '-hda', f"{vm_name}.raw", '-m', configure['memory'], '-smp', configure['cpu']]
    if configure.get('kvm') == 'True':
        cmd.append('-enable-kvm')
    if configure.get('efi') == 'True':
        cmd.append('-bios')
        cmd.append('/usr/share/ovmf/OVMF.fd')
    if configure.get('iso') and os.path.exists(configure['iso']):
        cmd.append('-cdrom')
        cmd.append(configure['iso'])
    subprocess.run(cmd)


if __name__ == "__main__":
    main()
