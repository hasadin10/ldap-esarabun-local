import subprocess
import os
import sys

def add_specialist_users(ldap_server, admin_dn, admin_password, num_users=9):
    ldif_content = ""
    # Base DN สำหรับผู้ใช้ใหม่ โปรดตรวจสอบว่าถูกต้องตามโครงสร้าง LDAP ของคุณ
    base_dn = "ou=Specialist,ou=Executives,dc=department-of-learning-encouragement,dc=com"
    for i in range(1, num_users + 1):
        cn_name = f"Specialist {i}"
        sn_value = "Specialist"
        uid_value = f"specialist.{i}"

        # สร้าง LDIF entry สำหรับผู้ใช้แต่ละคน
        ldif_content += f"""
dn: cn={cn_name},{base_dn}
objectClass: inetOrgPerson
objectClass: organizationalPerson
objectClass: person
cn: {cn_name}
sn: {sn_value}
uid: {uid_value}

"""

    # กำหนดโฟลเดอร์และเส้นทางสำหรับไฟล์ LDIF
    ldif_folder = "ldif_files"
    output_ldif_filename = os.path.join(ldif_folder, "specialists.ldif")

    try:
        # สร้างโฟลเดอร์ถ้ายังไม่มี
        if not os.path.exists(ldif_folder):
            os.makedirs(ldif_folder)
            print(f"Created folder: '{ldif_folder}'")

        # สร้างไฟล์ LDIF ชั่วคราวในเครื่องโฮสต์
        with open(output_ldif_filename, "w", encoding="utf-8") as f:
            f.write(ldif_content.strip())
        print(f"LDIF file '{output_ldif_filename}' created successfully.")

        # คัดลอกไฟล์ LDIF เข้าไปใน Docker container
        print(f"Copying '{output_ldif_filename}' to '{ldap_server}' container...")
        # แก้ไขจุดนี้: คัดลอกไฟล์ไปยัง /tmp/ โดยตรง
        subprocess.run(
            ["docker", "cp", output_ldif_filename, f"{ldap_server}:/tmp/specialists.ldif"],
            check=True,
            text=True,
            capture_output=True
        )
        print("File copied successfully.")
        
        # เพิ่มผู้ใช้ใน LDAP โดยใช้ไฟล์ LDIF ที่คัดลอกไป
        print("Adding users to LDAP...")
        # แก้ไขจุดนี้: อ้างอิงไฟล์ใน /tmp/ โดยตรง
        ldapadd_command = [
            "docker", "exec", ldap_server, "ldapadd", "-x",
            "-D", admin_dn, "-w", admin_password,
            "-f", "/tmp/specialists.ldif"
        ]
        subprocess.run(
            ldapadd_command,
            check=True,
            text=True,
            capture_output=True
        )
        print(f"Successfully added {num_users} users to LDAP.")

    except subprocess.CalledProcessError as e:
        print(f"An error occurred while executing a Docker command:", file=sys.stderr)
        print(f"Command: {' '.join(e.cmd)}", file=sys.stderr)
        print(f"Error Output: {e.stderr}", file=sys.stderr)
        print(f"Standard Output: {e.stdout}", file=sys.stderr)
    except FileNotFoundError:
        print(f"Error: The Docker command was not found. Please ensure Docker is installed and in your PATH.", file=sys.stderr)
    # finally:
    #     # ล้างไฟล์ LDIF ชั่วคราว
    #     if os.path.exists(output_ldif_filename):
    #         os.remove(output_ldif_filename)
    #         print(f"Cleaned up temporary file: {output_ldif_filename}")
