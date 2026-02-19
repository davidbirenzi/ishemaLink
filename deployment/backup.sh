#!/bin/bash

BACKUP_DIR="/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ishemalink_$TIMESTAMP.sql"

mkdir -p $BACKUP_DIR

pg_dump -h db -U postgres ishemalink > $BACKUP_FILE

gzip $BACKUP_FILE

find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_FILE.gz"
