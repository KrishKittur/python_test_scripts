from mcap.reader import make_reader
import time
import can
import cantools
import sys

FILE_PATH = "test.mcap"

bus = can.Bus(channel="vcan0", interface="socketcan")
db = cantools.database.load_file('hytech.dbc')

messages_sent = 0

with open(FILE_PATH, 'rb') as f: 
    reader = make_reader(f)
    
    start_time = time.perf_counter()

    initial_message_time_ns = -1
    for schema, channel, message in reader.iter_messages(): 
        initial_message_time_ns = message.log_time
        break

    for schema, channel, message in reader.iter_messages(): 

        log_time_ns = message.log_time - initial_message_time_ns
        log_time_s = log_time_ns * 1e-9
        real_time_s = time.perf_counter() - start_time
        while real_time_s < log_time_s: 
            real_time_s = time.perf_counter() - start_time

        print(f"Log Time: {log_time_s}")
        print(f"Real Time: {real_time_s}")

        dbc_message = None
        try:
            dbc_message = db.get_message_by_name(channel.topic.upper())
        except KeyError:
            continue

        msg = can.Message(arbitration_id=dbc_message.frame_id, data=[67, 67, 67, 67, 67, 67, 67, 67], is_extended_id=False)
        bus.send(msg)
        messages_sent += 1

print(f"Messages Sent: {messages_sent}")

bus.shutdown()
        
        

