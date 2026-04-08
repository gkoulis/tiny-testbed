#!/bin/bash

set -e

PROJECT_DIR="tiny-testbed"
SOURCE_DIR="tinytestbed"

LOCAL_DIR="../"
REMOTE_DIR="~/${PROJECT_DIR}"

REQUIREMENTS_FILE="requirements.txt"

RPI_NUMBER="$1"
ACTIVATE="$2"

if [ -z "$RPI_NUMBER" ]; then
  echo "Usage: $0 <pi_number> [--activate]"
  exit 1
fi

RPI_HOST="raspberrypi${RPI_NUMBER}.local"
RPI_USER="wolfie"

read -s -p "🔐 SSH Password for ${RPI_USER}@${RPI_HOST}: " SSHPASS
echo

SSH_CMD="sshpass -p ${SSHPASS} ssh"
RSYNC_CMD="sshpass -p ${SSHPASS} rsync"

$SSH_CMD "${RPI_USER}@${RPI_HOST}" "mkdir -p ${REMOTE_DIR}"

$RSYNC_CMD -avz --exclude='__pycache__' "${LOCAL_DIR}${SOURCE_DIR}/" "${RPI_USER}@${RPI_HOST}:${REMOTE_DIR}/${SOURCE_DIR}/"

$RSYNC_CMD -avz "${LOCAL_DIR}${REQUIREMENTS_FILE}" "${RPI_USER}@${RPI_HOST}:${REMOTE_DIR}/"

$SSH_CMD "${RPI_USER}@${RPI_HOST}" "cd ${REMOTE_DIR} && ([ -d venv ] || python3 -m venv venv)"

if [ "$ACTIVATE" == "--activate" ]; then
  $SSH_CMD "${RPI_USER}@${RPI_HOST}" "cd ${REMOTE_DIR} && source venv/bin/activate && pip install --upgrade pip && pip install -r ${REQUIREMENTS_FILE}"
fi

$RSYNC_CMD -avz "${LOCAL_DIR}automation/tinytestbed-source.service" "${RPI_USER}@${RPI_HOST}:${REMOTE_DIR}/"
$RSYNC_CMD -avz "${LOCAL_DIR}automation/tinytestbed-aggregator.service" "${RPI_USER}@${RPI_HOST}:${REMOTE_DIR}/"

$SSH_CMD "${RPI_USER}@${RPI_HOST}" "sudo mv ${REMOTE_DIR}/tinytestbed-*.service /etc/systemd/system/ && \
  sudo systemctl daemon-reload && \
  sudo systemctl enable tinytestbed-source.service && \
  sudo systemctl enable tinytestbed-aggregator.service"

echo "✅ Done deploying to ${RPI_HOST}"
