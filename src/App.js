import { useState, useEffect, useRef } from 'react';
import './App.css';

const SERVER_URL = "ws://localhost:8765";
const uuid = () => Math.random().toString(36).slice(2);

function App() {
  // declare variables
  const [ws, setWs] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [name, setName] = useState("");
  const chatEndRef = useRef(null);
  const [usersTyping, setUsersTyping] = useState(new Set());

  // prompt for name and connect to websocket server
  useEffect(() => {
    const name = prompt("Enter your name:") || "Anonymous";
    setName(name);

    // create websocket connection
    const socket = new WebSocket(SERVER_URL);

    // open connection
    socket.onopen = () => {
      console.log("Connected to server");
    };

    // allow receiver to get messages
    socket.onmessage = (event) => {
      const message = JSON.parse(event.data);
      // typing events
      if(message.type === 'typing') {
        setUsersTyping(prev => new Set(prev).add(message.name));
        return;
      }
      if(message.type === 'stop_typing') {
        setUsersTyping(prev => {
          const copy = new Set(prev);
          copy.delete(message.name);
          return copy;
        });
        return;
      }

      // delivered receipt
      if(message.type === 'delivered') {
        setMessages(prev => prev.map(m => m.id === message.id ? { ...m, delivered: true } : m));
        return;
      }

      // regular message
      if(message.type === 'message') {
        // send delivered receipt back
        socket.send(JSON.stringify({
          type: 'delivered',
          id: message.id,
          name
        }));
        setMessages((prev) => [...prev, message]);
      }
    };
    setWs(socket);

    // clean up after
    return () => socket.close();
  }, []);

  // auto-scroll chat to bottom whenever messages change
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth"} );
  }, [messages]);

  // function to send a message
  const sendMessage = () => {
    if (!input || !ws) return;
    const message = {
      id: uuid(),
      type: 'message',
      name: name,
      text: input,
      timestamp: currentTimestamp(),
    };
    ws.send(JSON.stringify(message));
    setMessages((prev) => [...prev, {...message, self: true, delivered: false }]);
    setInput(''); 
  };

  // function to get current timestamp
  const currentTimestamp = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: true });

  // ui
  return (
    <div className='chat-container'>
      <div className='chat-box'>
        {messages.map((m, i) => (
          <div key={i} className={`bubble-wrapper ${m.self ? 'self-wrap' : 'other-wrap'}`}>
            <div className={`bubble ${m.self ? 'self' : 'other'}`}>
              {m.text}
            </div>
            <div className='timestamp'>
              {m.timestamp}
              {m.self && m.delivered && <span> · Delivered</span>}
            </div>
          </div>
        ))}
        <div ref={chatEndRef}></div>
      </div>
      {usersTyping.size > 0 && (
        <div className='typing-indicator'>
          {Array.from(usersTyping).join(', ')} is typing...
        </div>
      )}
      <div className='input-area'>
        <textarea value={input} onChange={(e) => {
          setInput(e.target.value);

          // send typing event
          if(ws) {
            ws.send(JSON.stringify({ type: 'typing', name }));
            // stop typing after idle
            clearTimeout(window.stopTypingTimeout);
            window.stopTypingTimeout = setTimeout(() => {
              ws.send(JSON.stringify({ type: 'stop_typing', name }));
            }, 900);
          }
        }} 
        onKeyDown={(e) => {
          if(e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
          }
        }}
        placeholder='Type a message...' className='chat-input'
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}

export default App;
