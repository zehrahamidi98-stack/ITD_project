import asyncio
import paho.mqtt.client as mqtt
from bleak import BleakClient
import threading
import json

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
CHAR_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"


TAGS = {
    "101": "AA:BB:CC:DD:EE:FF",
    "102": "11:22:33:44:55:66",
}

class ESLGateway:
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self.mqtt_client = mqtt.Client()
        
    def on_mqtt_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print(f"Connected to MQTT Broker at {MQTT_BROKER}:{MQTT_PORT}")
            client.subscribe("BG/tag/+/payload")
            print("Subscribed to: BG/tag/+/payload")
        else:
            print(f"Connection failed with code {rc}")

    def on_mqtt_message(self, client, userdata, msg):
        topic_parts = msg.topic.split('/')
        
        if len(topic_parts) < 3:
            print(f"Invalid topic format: {msg.topic}")
            return
            
        tag_id = topic_parts[2]
        
        try:
           
            rich_data = json.loads(msg.payload.decode('utf-8'))
            print(f"Received JSON for Tag {tag_id}: {rich_data}")
            
            
            simple_payload = self.translate_to_tag_format(rich_data)
            
        except json.JSONDecodeError:
           
            print(f"Raw data (not JSON): {msg.payload}")
            simple_payload = msg.payload
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            return
        

        asyncio.run_coroutine_threadsafe(
            self.send_to_tag(tag_id, simple_payload, rich_data),
            self.loop
        )
    
    def translate_to_tag_format(self, data):
       

        sku = data.get("sku", "Product")
        price = data.get("price", 0)
        currency = data.get("currency", "SEK")
        
       
        persian_names = {
            "Banana": "Banana",
            "Apple": "Apple",
            "Orange": "orange",
            "Milk": "Milk",
            "Bread": "Bread",
        }
        
        if sku in persian_names:
            sku = persian_names[sku]
        
        
        simple_format = f"{sku}|{price} {currency}"
        
       
        if len(simple_format) > 30:
            simple_format = simple_format[:27] + "..."
        
        print(f"Translation: {data.get('sku')} -> {simple_format}")
        return simple_format.encode('utf-8')

    async def send_to_tag(self, tag_id, simple_payload, original_data=None):
        address = TAGS.get(tag_id)
        if not address:
            print(f"Tag {tag_id} address not found!")
            self.send_ack(tag_id, False, "unknown_tag")
            return

        try:
            
            async with BleakClient(address, timeout=5.0) as client:
                print(f"Connected to BLE Tag {tag_id}")
                
                
                await client.write_gatt_char(CHAR_UUID, simple_payload)
                print(f"Sent to Tag: {simple_payload.decode('utf-8')}")
                
                
                self.send_ack(tag_id, True, None, original_data)
                
        except asyncio.TimeoutError:
            print(f"Timeout connecting to Tag {tag_id}")
            self.send_ack(tag_id, False, "timeout")
        except Exception as e:
            print(f"Failed to send to Tag {tag_id}: {e}")
            self.send_ack(tag_id, False, str(e))

    def send_ack(self, tag_id, success, error_reason=None, original_data=None):
       
        ack_data = {
            "tag_id": tag_id,
            "success": success,
            "timestamp": self._get_timestamp()
        }
        
        if success:
            ack_data["message"] = "displayed"
            if original_data:
                ack_data["price"] = original_data.get("price")
                ack_data["sku"] = original_data.get("sku")
            print(f"ACK sent for Tag {tag_id}")
        else:
            ack_data["error"] = error_reason
            print(f"FAIL sent for Tag {tag_id}: {error_reason}")
        
        self.mqtt_client.publish(f"BG/tag/{tag_id}/ack", json.dumps(ack_data))
    
    def _get_timestamp(self):
        from datetime import datetime
        return datetime.now().isoformat()

    def run(self):
        
        self.mqtt_client.on_connect = self.on_mqtt_connect
        self.mqtt_client.on_message = self.on_mqtt_message
        
        
        try:
            self.mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
            self.mqtt_client.loop_start()
            print(f"MQTT connecting to {MQTT_BROKER}:{MQTT_PORT}")
        except Exception as e:
            print(f"MQTT connection error: {e}")
            return
        
        
        print("Gateway is running (Bridge Mode + JSON Translation)")
        print(f"Registered tags: {list(TAGS.keys())}")
        print("-" * 50)
        
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

if __name__ == "__main__":
    gateway = ESLGateway()
    gateway.run()

    
