import pandas as pd
import matplotlib.pyplot as plt

# load csv
df = pd.read_csv('latency_results.csv')

# split into two tests (message size and chat history)
message_df = df[df['Test'] == 'message_size']
history_df = df[df['Test'] == 'chat_history']

# graph 1: message size vs latency
plt.figure(figsize = (8, 5))
plt.plot(message_df['Size/History'], message_df['HTTP_Latency'], marker = 'o', label = 'HTTP')
plt.plot(message_df['Size/History'], message_df['WS_Latency'], marker = 'o', label = 'WebSocket')
plt.title('Message Size vs Latency')
plt.xlabel('Message Size (characters)')
plt.ylabel('Latency (seconds)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('message_size_latency.png', dpi = 300)
plt.close()

# graph 2: chat history size vs latency
plt.figure(figsize = (8, 5))
plt.plot(history_df['Size/History'], history_df['HTTP_Latency'], marker = 'o', label = 'HTTP')
plt.plot(history_df['Size/History'], history_df['WS_Latency'], marker = 'o', label = 'WebSocket')
plt.title('Chat History Size vs Latency')
plt.xlabel('Number of Messages')
plt.ylabel('Latency (seconds)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('chat_history_latency.png', dpi = 300)
plt.close()

print('Graphs generated:')
print(' - message_size_latency.png')
print(' - chat_history_latency.png')