import network
import time
import socket
from machine import Pin, PWM
from time import sleep
import dht


led=Pin("LED", Pin.OUT)
from umqtt.simple import MQTTClient

# Yhdistetään Iphonen tukiasemaan
SSID = "iPhone (Jenny)"
PASSWORD = "11221122"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Yhdistetään verkkoon...")

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]
print("IP osoite:",ip)

addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP palvelin toimii")

while True:
    print("Odotetaan yhteyttä...")
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    if "GET /send/temperature/and/humidity" in request:
        led.on()
        
        client=MQTTClient(b"picow","iot.research.hamk.fi",keepalive=60)
        client.connect()

        sensor = dht.DHT22(machine.Pin(16))
        sensor.measure()
        temperatureA = sensor.temperature()
        humidityB = sensor.humidity()

        client.publish(b"HAMK/Fo/DHT22/1022073/lampotila", str(temperatureA))
        client.publish(b"HAMK/Fo/DHT22/1022073/kosteus", str(humidityB))

        print(temperatureA)
        print(humidityB)

        print("MQTT-viesti lähetetty")

    
    #elif "GET /send/temperature/and/humidity" in request:
     #  led.off()

    html = """
<html>
 <body>
  <h1>Pico W</h1>
   <p>IP address: """ + ip + """</p>
    <p><a href="/send/temperature/and/humidity"><button>Send temperature and humidity</button></a></p>
  </body>
</html>
"""


    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    conn.close()


