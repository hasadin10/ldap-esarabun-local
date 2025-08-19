import subprocess
import os
import sys


def add_central_agency(ldap_server, admin_dn, admin_password):
    ldif_folder = "ldif_files"
    parent_ou_dn = "ou=Central Agency,dc=department-of-learning-encouragement,dc=com"
    ou_names = [
        "Office of the Secretary",
        "Human Resource Management Division",
        "Excise Department",

    ]
    try:
        # Create a dedicated folder for LDIF files if it doesn't exist
        if not os.path.exists(ldif_folder):
            os.makedirs(ldif_folder)
            print(f"Created folder for LDIF files: '{ldif_folder}'")

        for ou_name in ou_names:
            # Construct the full DN for the new OU
            new_ou_dn = f"ou={ou_name},{parent_ou_dn}"

            # LDIF content to create the new OU
            ldif_content = f"""
dn: {new_ou_dn}
objectClass: organizationalUnit
ou: {ou_name}
            """
            # Define the filename for this specific OU
            output_ldif_filename = os.path.join(
                ldif_folder, f"{ou_name.replace(' ', '_').lower()}.ldif"
            )

            # Save the LDIF content to a file
            with open(output_ldif_filename, "w", encoding="utf-8") as f:
                f.write(ldif_content.strip())
            print(f"Created LDIF file: '{output_ldif_filename}'")

            # --- Docker commands to add the OU ---

            # Copy the LDIF file into the Docker container
            print(f"Copying '{output_ldif_filename}' to '{ldap_server}' container...")
            subprocess.run(
                [
                    "docker",
                    "cp",
                    output_ldif_filename,
                    f"{ldap_server}:/tmp/{os.path.basename(output_ldif_filename)}",
                ],
                check=True,
                text=True,
                capture_output=True,
            )
            print("File copied successfully.")

            # Add the OU to LDAP using the copied LDIF file
            print(f"Adding OU '{ou_name}' to LDAP...")
            ldapadd_command = [
                "docker",
                "exec",
                ldap_server,
                "ldapadd",
                "-x",
                "-D",
                admin_dn,
                "-w",
                admin_password,
                "-f",
                f"/tmp/{os.path.basename(output_ldif_filename)}",
            ]
            subprocess.run(ldapadd_command, check=True, text=True, capture_output=True)
            print(f"Successfully added OU: '{ou_name}'.")

    except subprocess.CalledProcessError as e:
        print(f"An error occurred while executing a Docker command:", file=sys.stderr)
        print(f"Command: {' '.join(e.cmd)}", file=sys.stderr)
        print(f"Error Output: {e.stderr}", file=sys.stderr)
        print(f"Standard Output: {e.stdout}", file=sys.stderr)
    except FileNotFoundError:
        print(
            f"Error: The Docker command was not found. Please ensure Docker is installed and in your PATH.",
            file=sys.stderr,
        )
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
