import network
import time
import socket
from machine import Pin, PWM
from time import sleep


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
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    if "GET /led/on" in request:
        led.on()
    elif "GET /led/off" in request:
        led.off()

    html = """
<html>
 <body>
  <h1>Pico W</h1>
   <p>IP address: """ + ip + """</p>
    <p><a href="/led/on"><button>LED on</button></a></p>
  </body>
</html>
"""


    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)
    conn.close()


