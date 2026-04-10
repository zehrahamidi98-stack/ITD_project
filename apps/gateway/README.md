# Gateway

The gateway is the message-routing layer of the ESL platform. It ensures communication can flow cleanly between central services and device-facing channels.

## Role in the System

- Relays operational messages between backend-side and tag-side communication paths.
- Keeps messaging boundaries organized so each side can evolve with minimal coupling.
- Supports reliable end-to-end propagation of pricing and status events.

## Why It Matters

This module provides separation of concerns in the messaging architecture. It helps the platform remain maintainable as communication patterns grow.

## Audience

New contributors should think of this module as the bridge that connects application logic to device-oriented message flows.



# ESL Gateway - MQTT to BLE Bridge

A lightweight gateway that bridges communication between an MQTT broker and BLE tags.

it works as a simple translator: 

- Receives JSON messages via MQTT
- Converts them into a compact display format
- Sends them to BLE tags

Backend --MQTT--> Gateway --(BLE)--> Tag


Configure MQTT

- MQTT_BROKER = "localhost"
- MQTT_PORT = 1883


or via environment

- export MQTT_BROKER=localhost
- export MQTT_PORT=1883

BLE tags (update the tag dicitinary)

TAGS = {
    "101": "AA:BB:CC:DD:EE:FF",
    "102": "11:22:33:44:55:66",
}


 BLE UUIDS

- BLE_SERVICE_UUID = "xxxx"
- BLE_CHARACTERISTIC_UUID = "xxxx"


Installation
- pip install paho-mqtt bleak or pip install -r requirements.txt


RUN 
- python gateway_mqtt.py


Ttest 

- mosquitto_pub -h localhost -t "BG/tag/101/payload" -m '{"sku":"Banana","price":29.90,"currency":"SEK"}'

Listen 

- mosquitto_sub -h localhost -v -t "BG/tag/+/ack"

Incoming MQtt

{
  "sku": "Banana",
  "price": 29.90,
  "currency": "SEK"
}

Outgoing (BLE)
Banana/29.90 SEK


ACK response (Topic: BG/tag/{tag_id}/ack)

{
  "tag_id": "101",
  "success": true,
  "timestamp": "2026-04-09T10:00:00",
  "message": "displayed",
  "price": 29.9,
  "sku": "Banana"
}

Failure 

{
  "tag_id": "101",
  "success": false,
  "timestamp": "2026-04-09T10:00:00",
  "error": "timeout"
} 

Structure

- gateway/
  - gateway_mqtt.py
  - requrirements.txt
  - README.md
