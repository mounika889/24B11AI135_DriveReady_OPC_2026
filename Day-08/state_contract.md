# Shared-state contract
See TeamState in team.py for reader/writer comments. The app owns message and role; support owns draft; approval owns approved; operations owns estimate; marketing owns post; supervisor owns next. Workers update reply and done sequentially. Each request uses a new thread. Owner prefix is a local demonstration convention, not authentication.
