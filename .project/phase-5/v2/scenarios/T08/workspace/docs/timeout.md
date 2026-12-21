# Send timeout

- `Client` takes `timeout`, in seconds, as a new last argument. The default is 10.
- `Client.send` passes it to the transport as the keyword argument `timeout`, on every attempt. Transports written before this version do not accept it and must keep working.
- Configuration files get `"version": 2` and `"timeout_s"`. Files without a version are version 1. `load_config` returns version 1 files as version 2, with `timeout_s` 10, and keeps every other key, also those it does not know. Reading never writes to the file.
- `client_from_config` uses both values.
- Any other version raises `ValueError`.
