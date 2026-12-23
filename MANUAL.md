# Manual Document CyberFest CTFd setup

Hello Admins, here you will find the manual on what to do
after creating a VPS and cloning the repository into that vps.

## 1. Creating the CTFd server

1.1 Initial requirements

Before we get started, make sure to have docker installed in your system.
To install docker, you can run these commands:
```sh
curl -fsSL https://test.docker.com -o test-docker.sh
sudo sh test-docker.sh
```

1.2 Deploying CTFd

To startup the CTFd webserver, simply run the CTFd container image with this command
```sh
sudo docker run -p 80:8000 -d -it ctfd/ctfd
```

1.3 Initial setup

Access your CTFd instance and configure:
- Event Name
- Event Description
- Competition Mode (Team Mode / User Mode)
- Private Registration (Enable if you want to manually create accounts)
- Admin Credentials (Set username, email, and password)
- Branding (Upload logo, banner, and icon if available)
- Event Schedule (Set start and end times)

Here you guys can also setup themes and customize your CTFd instance a bit

1.4 Get CTFd Access Token

Log in as the CTF admin.

Navigate to Settings > Access Token.

Set the expiration date and generate a new token.

Example Credentials & Access Details:
```yaml
Admin Username: admin
Admin Email: admin@example.com
Admin Password: FakePassword
CTFd URL: http://123.123.123.125/
Access Token: ctfd_6d960f666a5180e4851f6779bee5dd59ddeb809c3986923eba00a597897b2268
```

## 2. Installing and Syncing up challenges

2.1 Setup of ctfcli

Once finished grabbing all your credentials, make
sure to have ctfcli installed in your webserver by running this command:
```sh
pip install ctfcli
```

Once that is done, inside the cyberfest-ctf-2026 repo, run `ctf init` to initialize
your ctfcli config. You will usually be given something like this:
```sh
Please enter CTFd instance URL: http://123.123.123.123
Please enter CTFd Admin Access Token: ctfd_6d960f666a5180e4851f6779bee5dd59ddeb809c3986923eba00a597897b2268
Any integrations to add: (comma-separated, leave blank for none)
Available: github, gitlab
Integrations:
Do you want to continue with http://123.123.123.123 and ctfd_6d960f666a5180e4851f6779bee5dd59ddeb809c3986923eba00a597897b2268 [Y/n]: y
Already in a git repo. Skipping git init.
...
```

2.2 Install, Sync and execute your challenges.

To install or Sync up your challenges, simply run the script
`find_directory_and_install_or_sync.sh` from the root of the git repo

```sh
chmod +x .scripts/find_directory_and_install_or_sync.sh
.scripts/find_directory_and_install_or_sync.sh
```

And with the format that we are using, for every challenge that requires
a web server or network service running, to run them all simply run the
`find_src_and_execute.sh` script from the root of the git repo

```sh
chmod +x .script/find_src_and_execute.sh
.script/find_src_and_execute.sh
```