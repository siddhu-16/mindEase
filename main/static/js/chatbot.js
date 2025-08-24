const chatbotChatBox = document.getElementById("chat-box");
const chatbotUserInput = document.getElementById("user-input");
const chatbotStressBar = document.getElementById("stress-bar");
const chatbotSendBtn = document.getElementById("send-btn");

let stressLevel = 20;
let conversation = []; 
let currentRequestController = null;
let conversationId = null;

document.addEventListener("DOMContentLoaded", () => {
  initializeChat();
  updateStressBar();
});

if (chatbotSendBtn) chatbotSendBtn.addEventListener("click", (e) => { e.preventDefault(); sendMessage(); });

chatbotUserInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

async function fetchConversationFromServer(convId) {
  if (!convId) {
    console.log("❌ No conversation ID provided to fetchConversationFromServer");
    return [];
  }
  
  console.log("🔍 Fetching conversation from:", `/api/conversation/${convId}/`);
  
  try {
    const res = await fetch(`/api/conversation/${convId}/`, { credentials: "same-origin" });
    console.log("📡 Conversation fetch response:", res.status, res.statusText);
    
    if (!res.ok) {
      console.warn("⚠️ fetchConversationFromServer status", res.status);
      return [];
    }
    
    const data = await res.json();
    console.log("📝 Conversation data received:", data);
    return data.messages || [];
  } catch (err) {
    console.error("❌ fetchConversationFromServer error:", err);
    return [];
  }
}

function renderFromServerMessages(messages) {
  console.log("🎨 Rendering server messages:", messages);
  
  if (!messages || messages.length === 0) {
    console.log("⚠️ No messages to render");
    return;
  }
  
  // server messages are { sender, text, timestamp }
  conversation = messages.map(m => ({
    role: m.sender === "user" ? "user" : "assistant",
    content: m.text
  }));
  
  console.log("🔄 Mapped conversation:", conversation);
  console.log("📱 Calling replayConversation...");
  replayConversation();
}

async function initializeChat() {
  console.log("🚀 Initializing chat...");

  // Clear the loading message first
  const loadingMsg = document.getElementById("loading-msg");
  if (loadingMsg) {
    loadingMsg.remove();
  }

  let serverData = null;
  try {
    console.log("📡 Fetching chat initialization from /api/chat...");
    const res = await fetch("api/chat", { credentials: "same-origin" });
    
    console.log("📡 Response status:", res.status, res.statusText);
    if (res.ok) {
      serverData = await res.json();
      console.log("📡 Server data received:", serverData);
    } else {
      console.warn("⚠️ Server returned error status:", res.status);
    }
  } catch (err) {
    console.warn("❌ Could not reach server for bootstrap:", err);
  }
  
  if (serverData && serverData.conversation_id) {
    conversationId = serverData.conversation_id;
    console.log("✅ Conversation ID set:", conversationId);
  }

  // 2) If we have a conversationId, fetch authoritative messages from DB and render them
  if (conversationId) {
    console.log("🔄 Fetching conversation history for ID:", conversationId);
    const serverMessages = await fetchConversationFromServer(conversationId);
    console.log("📝 Server messages received:", serverMessages);
    
    if (serverMessages && serverMessages.length > 0) {
      console.log("✅ Rendering conversation history with", serverMessages.length, "messages");
      renderFromServerMessages(serverMessages);
      if (typeof serverData?.stressLevel === "number") {
        stressLevel = clampStress(serverData.stressLevel);
        updateStressBar();
      }
      console.log("✅ Chat initialization complete with history");
      return;
    } else {
      console.log("⚠️ No server messages found for conversation:", conversationId);
    }
  } else {
    console.log("⚠️ No conversation ID received from server");
  }

  // 3) No persisted DB conversation: show welcome message from server (or fallback)
  let welcome = "Hello. How are you feeling today?";
  if (serverData) {
    if (serverData.welcome_message) welcome = serverData.welcome_message;
    if (typeof serverData.stressLevel === "number") {
      stressLevel = clampStress(serverData.stressLevel);
      updateStressBar();
    }
    if (serverData.conversation_id) conversationId = serverData.conversation_id;
  }

  console.log("📝 Showing welcome message:", welcome);
  // show welcome locally (will be persisted on first interaction when backend creates messages)
  appendMessage("assistant", welcome);
  conversation = [{ role: "assistant", content: welcome }];
  chatbotChatBox.scrollTop = chatbotChatBox.scrollHeight;
  console.log("✅ Chat initialization complete with welcome message");
}

function clampStress(v) {
  return Math.max(0, Math.min(100, Math.round(v)));
}

async function sendMessage() {
  const msg = chatbotUserInput.value.trim();
  if (!msg) return;

  appendMessage("user", msg);
  chatbotUserInput.value = "";
  chatbotUserInput.disabled = true;

  const thinkingEl = appendMessage("assistant", "Thinking...");
  thinkingEl.classList.add("typing");

  // Maintain an in-memory conversation to send a sensible context to the server
  conversation.push({ role: "user", content: msg });
  if (conversation.length > 40) conversation = conversation.slice(-40);

  if (currentRequestController) currentRequestController.abort();
  currentRequestController = new AbortController();

  try {
    console.log("📤 Sending request with conversation:", conversation);
    
    // send latest conversation context (client-sourced) + optional conversation_id
    const response = await fetch("api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      signal: currentRequestController.signal,
      body: JSON.stringify({
        conversation,
        conversation_id: conversationId,
      }),
    });

    console.log("📡 Response received:", response.status, response.statusText);

    if (!response.ok) throw new Error(`Server returned ${response.status}`);

    const data = await response.json();
    console.log("📝 Response data:", data);

    if (data.conversation_id) {
      conversationId = data.conversation_id;
      console.log("✅ Updated conversation ID:", conversationId);
    }

    // After POST succeed, fetch authoritative server conversation and render it
    if (conversationId) {
      console.log("🔄 Fetching updated conversation from server...");
      const serverMessages = await fetchConversationFromServer(conversationId);
      if (serverMessages && serverMessages.length) {
        console.log("✅ Rendering server messages");
        renderFromServerMessages(serverMessages);
      } else {
        console.log("⚠️ No server messages, using response data");
        const reply = data.reply ?? "Sorry, I didn't get a response.";
        thinkingEl.classList.remove("typing");
        thinkingEl.innerText = reply;

        const lastIsAssistant = conversation.length && conversation[conversation.length - 1].role === "assistant";
        if (!lastIsAssistant) conversation.push({ role: "assistant", content: reply });
      }
    } else {
      console.log("⚠️ No conversation ID, using direct response");
      // if server didn't give a conversation_id, still show reply from POST
      const reply = data.reply ?? "Sorry, I didn't get a response.";
      thinkingEl.classList.remove("typing");
      thinkingEl.innerText = reply;
      conversation.push({ role: "assistant", content: reply });
    }

    if (typeof data.stressLevel === "number") {
      stressLevel = clampStress(data.stressLevel);
      console.log("📊 Updated stress level:", stressLevel);
    }

    updateStressBar();
  } catch (error) {
    console.error("❌ Chat error:", error);
    thinkingEl.classList.remove("typing");
    thinkingEl.innerText =
      error.name === "AbortError"
        ? "Request canceled."
        : "Sorry, something went wrong. Please try again.";
  } finally {
    chatbotUserInput.disabled = false;
    chatbotUserInput.focus();
    currentRequestController = null;
    chatbotChatBox.scrollTop = chatbotChatBox.scrollHeight;
  }
}

function appendMessage(role, text) {
  console.log(`📝 Appending ${role} message:`, text.substring(0, 50) + "...");

  const msgEl = document.createElement("div");
  const timeSpan = document.createElement("span");
  timeSpan.className = "text-xs text-gray-400 ml-2";
  timeSpan.innerText = ` ${formatTime(new Date())}`;

  // Handle JSON responses from server - FIXED VERSION
  if (role === "assistant" && typeof text === "string") {
    try {
      const parsed = JSON.parse(text);
      if (parsed.reply) {
        text = parsed.reply;
        console.log("📝 Extracted reply from JSON:", text.substring(0, 50) + "...");
      }
    } catch (err) {
      // Not JSON, use text as-is
      console.log("📝 Using text as-is (not JSON):", text.substring(0, 50) + "...");
    }
  }

  if (role === "user") {
    msgEl.className = "user-msg p-2 mb-2 text-right";
    msgEl.innerText = text;
    msgEl.appendChild(timeSpan);
  } else {
    msgEl.className = "bot-msg p-2 mb-2";
    msgEl.innerText = text;
    msgEl.appendChild(timeSpan);
  }

  chatbotChatBox.appendChild(msgEl);
  chatbotChatBox.scrollTop = chatbotChatBox.scrollHeight;
  return msgEl;
}

function updateStressBar() {
  chatbotStressBar.style.width = stressLevel + "%";
  chatbotStressBar.className = "stress-indicator h-3 rounded-lg";
  if (stressLevel < 40) {
    chatbotStressBar.classList.add("bg-green-500");
  } else if (stressLevel < 70) {
    chatbotStressBar.classList.add("bg-yellow-500");
  } else {
    chatbotStressBar.classList.add("bg-red-500");
  }
}

function formatTime(date) {
  const h = String(date.getHours()).padStart(2, "0");
  const m = String(date.getMinutes()).padStart(2, "0");
  return `${h}:${m}`;
}

function sendQuickReply(text) {
  chatbotUserInput.value = text;
  sendMessage();
}

function replayConversation() {
  console.log("🔄 Replaying conversation with", conversation.length, "messages");
  console.log("📝 Messages to display:", conversation);
  
  // Clear the chat box completely - FIXED: Use correct variable name
  chatbotChatBox.innerHTML = "";
  console.log("🧹 Chat box cleared");
  
  // Display each message
  conversation.forEach((msg, index) => {
    console.log(`📤 Appending message ${index + 1}:`, msg.role, msg.content.substring(0, 50) + "...");
    appendMessage(msg.role, msg.content);
  });
  
  // Scroll to bottom to show latest messages - FIXED: Use correct variable name
  chatbotChatBox.scrollTop = chatbotChatBox.scrollHeight;
  
  console.log("✅ Conversation replay complete. Total messages displayed:", chatbotChatBox.children.length);
  updateStressBar();
}