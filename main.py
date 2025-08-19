from ldap_utils.add_specialist import add_specialist_users
from ldap_utils.add_central_agency import add_central_agency
from Config.variable import *

if __name__ == "__main__":

    # --- เรียกใช้ฟังก์ชันด้วยพารามิเตอร์ที่กำหนด ---
    add_specialist_users(
        ldap_server=LDAP_SERVER,
        admin_dn=LDAP_ADMIN_DN,
        admin_password=LDAP_ADMIN_PASSWORD,
        num_users=9,
    )

    # add_central_agency(
    #     ldap_server=LDAP_SERVER,
    #     admin_dn=LDAP_ADMIN_DN,
    #     admin_password=LDAP_ADMIN_PASSWORD,
    # )


