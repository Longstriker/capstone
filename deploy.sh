#! /usr/bin/env bash
DEPLOY_DIR=/opt/squidproquo

function install_prereqs {
    sudo apt install -y git python3-venv
}

function clone_repo {
    sudo git clone https://nhines:glpat-shanbVcFWV33S74_RXSD@gitlab.cnsalab.net/nhines/capstone.git $DEPLOY_DIR
    sudo python3 -m venv $DEPLOY_DIR/venv
    sudo chown -R cicd:users $DEPLOY_DIR
}

function configure_system_service_discord_bot {
    cat > /lib/systemd/system/squidproquo.service <<EOF
[Unit]
Description=squidproquo discord bot
After=syslog.target
After=network.target

[Service]
Type=simple
User=cicd
Group=cicd
ExecStart=/opt/squidproquo/venv/bin/squid
Restart=always
RestartSec=20

[Install]
WantedBy=multi-user.target
EOF
    sudo ln -sf /lib/systemd/system/squidproquo /etc/systemd/system/squidproquo
    sudo systemctl daemon-reload
    sudo systemctl restart squidproquo
}

function configure_system_service_flask_webserver {
    cat > /lib/systemd/system/squidproquo-webserver.service <<EOF
[Unit]
Description=squidproquo webserver
After=syslog.target
After=network.target

[Service]
Type=simple
User=cicd
Group=cicd
ExecStart=/opt/squidproquo/venv/bin/flask
Restart=always
RestartSec=20

[Install]
WantedBy=multi-user.target
EOF
    sudo ln -sf /lib/systemd/system/squidproquo-webserver /etc/systemd/system/squidproquo-webserver
    sudo systemctl daemon-reload
    sudo systemctl restart squidproquo-webserver

}

function configure_system_service_squidproquo_twitch {
    cat > /lib/systemd/system/squidproquo-twitch.service <<EOF
[Unit]
Description=squidproquo twitchy bot
After=syslog.target
After=network.target

[Service]
Type=simple
User=cicd
Group=cicd
ExecStart=/opt/squidproquo/venv/bin/twitch
Restart=always
RestartSec=20

[Install]
WantedBy=multi-user.target
EOF
    sudo ln -sf /lib/systemd/system/squidproquo-twitch /etc/systemd/system/squidproquo-twitch
    sudo systemctl daemon-reload
    sudo systemctl restart squidproquo-twitch

}

install_prereqs

if [ ! -d $DEPLOY_DIR ]
then
    clone_repo
    cd $DEPLOY_DIR
else 
    cd $DEPLOY_DIR
    sudo rm -rf $DEPLOY_DIR/squidproquo/.env
    git pull origin main
fi

. ./venv/bin/activate
pip install -e .

sudo mv /home/cicd/.env $DEPLOY_DIR/squidproquo

configure_system_service_discord_bot
configure_system_service_flask_webserver
configure_system_service_squidproquo_twitch