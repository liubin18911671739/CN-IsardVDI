#!/bin/bash

set -xe

# Keep all config (including rethinkdb scrape config) in config.yml so no
# runtime package installation or yq download is required.
cp /etc/agent/config.yml /etc/agent/agent.yml

/bin/agent -config.file=/etc/agent/agent.yml -config.expand-env=true --metrics.wal-directory=/tmp/agent/data
