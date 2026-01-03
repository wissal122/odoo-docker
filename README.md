# odoo-docker

Odoo project with custom addons including `enregistrement_visiteurs`.

How to run:
1. docker-compose up -d --build
2. docker-compose exec odoo_app odoo -d odoo_db -u enregistrement_visiteurs --stop-after-init

Notes:
- Remove or sanitize `config/odoo.conf` before pushing if it contains DB credentials.
- The `addons` folder contains custom modules.
