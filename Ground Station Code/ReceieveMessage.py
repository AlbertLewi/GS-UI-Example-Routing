"""
Faults to watch out for on STM32 side: UART config mismatches
"""
import csv #Use to backlog data
import random
import threading
import os #Use to define path for backlog data
from queue import Queue #Use to queue incoming data call backs
from digi.xbee.devices import XBeeDevice #XBee library
import serial #Use to communicate via commands to OBM

port = "Specify Port" #Port
baud_rate = 115200 # Specify based on set up
var = 1

"""Define Device, open and start queue """
device = XBeeDevice(port, baud_rate)
device.open()
queue = Queue()

"""Receive message callback"""

def data_receive_callback(xbee_message):
    data = xbee_message.data
    return data #Return may not work down the line

telemetry_in_bytes = device.add_data_received_callback(data_receive_callback)

"""Parser function to effectively parse xbee_message for interpretation
Parse: telemetry_in_bytes var
Requires: Construction of payload string on STM32 side 
"""
#Basic function for now that is POC, down the line this needs to be complex inorder to support a binary payload
#This function may also be used to classify telemetry into distinct categories, useful for UI integration
def parse_payload(payload):
    print("Parsing payload...")
    telemetry = payload.decode()
    print(telemetry) #Method is POC, only works if data is understandable string
    return telemetry

"""Add a parsed message to queue when received from sender
Requires: Parser function with returned parsed telemetry
"""
def data_receive_queue(messages):  # Var with meta-data and payload
    #Create data library with random for now
    data = {
        "alt": random.uniform(0, 100),
        "vel": random.randint(0, 200),
        "ax": round(random.uniform(-10, 10), 2),
        "ay": round(random.uniform(-10, 10), 2),
        "az": round(random.uniform(-10, 10), 2)
    }

    queue.put(data)

#threading.Thread(target=data_receive_queue(), daemon=True).start()

"""Test Receiving of message in queue, Fault 1, good for fast prototyping"""
#try:
    #while not queue.empty():
        #message = queue.get()
        #print(message + " :: Test")
        #queue.task_done()
#except queue.empty() is False:
    #print("No telemetry in queue")

"""Set cap for queue, backlog items, and clear. Fault 2"""

#If queue reaches 1000 items (Overload), backlog in CSV and clear
#Preferably want all queue items to be instantaneously processed, keeping queue short

"""Function that adds queue data to CSV if queue were to overload.
 Function still needs to define what to write in the row based off of payload string """
def log_overload_queue_data(q, filename="telemetry_clear.csv"):
    with open(filename, mode="a", newline="") as csvfile:
        file_exists = os.path.isfile(filename)
        writer = csv.writer(csvfile)
        while not q.empty():
            size = q.qsize()
            get = q.get()
            if not file_exists:
                writer.writerow(["Timestamp", "Data"])
            writer.writerow("NEED TO INSERT PACKET INFORMATION")
    print("CSV WROTE TO | Queue size was: " + str(size))

MAX_QUEUE_SIZE = 1000 #Define Max size for queue

if queue.qsize() >= MAX_QUEUE_SIZE:
    log_overload_queue_data(queue) #Get handles clearing

"""
TEST/HAVE A MAIN FUNCTION
"""
while True:
    print("Hello")
    payload = parse_payload(telemetry_in_bytes)
    print("Received telemetry in: " + str(payload))


#Intention call xbee message from queue and take data




