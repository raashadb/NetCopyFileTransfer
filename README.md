# NetCopy File Transfer

A Python TCP file transfer system with checksum verification.

## Description

A complete client/server file transfer solution with data integrity verification. Includes three components: a checksum server for storing file hashes, a file transfer client, and a file transfer server. Uses MD5/CRC checksums to verify successful transfers.

## Components

### Checksum Server
Stores and retrieves file checksums with expiration.

### NetCopy Client
- Connects to server and transfers file bytes
- Calculates checksum during transfer
- Uploads checksum to Checksum server

### NetCopy Server
- Receives file bytes and saves to disk
- Retrieves checksum from Checksum server
- Verifies file integrity after transfer

## Usage

```bash
# Start checksum server
python checksum_srv.py localhost 5000

# Start file server
python netcopy_srv.py localhost 6000 localhost 5000 12345 output.txt

# Send file from client
python netcopy_cli.py localhost 6000 localhost 5000 12345 input.txt
```

## Output

- `CSUM OK` - Transfer verified successfully
- `CSUM CORRUPTED` - File integrity check failed

## Files

- `checksum_srv.py` - Checksum storage server
- `netcopy_cli.py` - File transfer client
- `netcopy_srv.py` - File transfer server
