# WebSocket Real-time Monitoring

## 1. Overview

MechSense-AI provides a WebSocket endpoint for real-time sensor reading notifications.

When a sensor reading is successfully saved, the backend broadcasts an event to connected monitoring clients.

## 2. Endpoint

Local development:

```text
ws://localhost:8000/api/v1/ws/monitoring
```

Production deployments using TLS should use `wss://`.

## 3. Event Format

Event name: `sensor_reading_created`

Example payload (illustrative):

```json
{
  "event": "sensor_reading_created",
  "data": {
    "id": 1,
    "machine_id": 1,
    "product_type": "M",
    "air_temperature": 298.5,
    "process_temperature": 308.5,
    "rotational_speed": 1500,
    "torque": 40.0,
    "tool_wear": 10,
    "recorded_at": "2026-12-30T12:00:00"
  }
}
```

The `data` object follows the `SensorReadingResponse` schema.

## 4. Event Trigger

The backend broadcasts the event after a sensor reading has been successfully committed to the database.

No event is generated when sensor reading validation or machine lookup fails.

## 5. Connection Lifecycle

1. Client connects to the WebSocket endpoint.
2. Server accepts the connection.
3. Server keeps the connection open.
4. Client may send text messages; the current implementation receives and ignores them.
5. Server broadcasts sensor reading events to connected clients.
6. Disconnected clients are removed from the connection manager.

## 6. Implementation Limitations

- Connections are managed in application memory.
- The current implementation supports broadcasting within a single server process.
- Multiple workers or server instances require a shared messaging mechanism such as Redis Pub/Sub.
- Events are not persisted for later delivery.
- Disconnected clients do not automatically receive missed events.
- Authentication and authorization must be addressed before production deployment.

## 7. Safety and Scope

This WebSocket endpoint provides monitoring notifications only.

It does not directly control machines, trigger shutdowns, or execute maintenance actions. Consequential industrial decisions must remain subject to authorized human approval.
