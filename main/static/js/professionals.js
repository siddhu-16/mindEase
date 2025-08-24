  // document.addEventListener("DOMContentLoaded", () => {
  //   loadDoctors();
  //   DoctorChat.initialize();
  // });

  // async function loadDoctors() {
  //   try {
  //     const response = await fetch("/api/doctors/");
  //     if (!response.ok) throw new Error("Failed to fetch doctors");

  //     const data = await response.json();
  //     const doctorSelect = document.getElementById("doctor-select");
  //     const profileSection = document.getElementById("doctor-profile");
  //     const doctorsMap = {};

  //     doctorSelect.innerHTML = '<option value="">-- Select Doctor --</option>';
  //     data.doctors.forEach((doc) => {
  //       doctorsMap[doc.id] = doc;
  //       const option = document.createElement("option");
  //       option.value = doc.id;
  //       option.textContent = `${doc.username} (${doc.specialization || "General"})`;
  //       doctorSelect.appendChild(option);
  //     });

  //     doctorSelect.addEventListener("change", function () {
  //       const selectedId = this.value;
  //       if (selectedId && doctorsMap[selectedId]) {
  //         const doc = doctorsMap[selectedId];
  //         document.getElementById("doctor-name").textContent = doc.username;
  //         document.getElementById("doctor-specialization").textContent = doc.specialization || "General";
  //         document.getElementById("doctor-avatar").src = doc.avatar_url || "{% static 'img/doctor-avatar.svg' %}";
  //         profileSection.classList.remove("hidden");

  //         DoctorChat.setDoctorId(doc.id);
  //       } else {
  //         profileSection.classList.add("hidden");
  //       }
  //     });
  //   } catch (err) {
  //     console.error("Error loading doctors:", err);
  //   }
  // }

  // const DoctorChat = (() => {
  //   const chatBox = document.getElementById("doctor-chat-box");
  //   const userInput = document.getElementById("doctor-user-input");
  //   const sendBtn = document.getElementById("doctor-send-btn");

  //   let doctorId = null;
  //   let socket = null;

  //   function initialize() {
  //     sendBtn.addEventListener("click", (e) => {
  //       e.preventDefault();
  //       sendMessage();
  //     });

  //     userInput.addEventListener("keydown", (e) => {
  //       if (e.key === "Enter" && !e.shiftKey) {
  //         e.preventDefault();
  //         sendMessage();
  //       }
  //     });
  //   }

  //   function setDoctorId(id) {
  //     doctorId = id;
  //     chatBox.innerHTML = `<p class="text-gray-400 text-center">Starting new conversation...</p>`;
  //     connectWebSocket();
  //   }

  // function connectWebSocket() {
  //   alert("You are now connected to the doctor. Please wait for their response.");
  //   if (socket) {
  //     socket.close();
  //   }

  //   if (!doctorId || doctorId === "0") {
  //     console.error("Doctor ID is missing.");
  //     return;
  //   }

  //   const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  //   const wsUrl = `${protocol}://${window.location.host}/ws/doctor_chat/${doctorId}/`;

  //   socket = new WebSocket(wsUrl);

  //   socket.onopen = () => {
  //     console.log("WebSocket connected.");
  //     if (chatBox) chatBox.innerHTML = "";
  //   };

  //   socket.onmessage = (event) => {
  //     try {
  //       const data = JSON.parse(event.data);
  //       appendMessage(data.sender, data.message);
  //     } catch (err) {
  //       console.error("Invalid WebSocket message:", err);
  //     }
  //   };

  //   socket.onclose = () => {
  //     console.log("WebSocket closed.");
  //   };

  //   socket.onerror = (error) => {
  //     console.error("WebSocket error:", error);
  //   };
  // }

  //   function sendMessage() {
  //     const msg = userInput.value.trim();
  //     if (!msg || !socket || socket.readyState !== WebSocket.OPEN) return;

  //     const payload = {
  //       message: msg,
  //       sender: "user",
  //     };

  //     socket.send(JSON.stringify(payload));
  //     userInput.value = "";
  //   }

  //   function appendMessage(sender, text) {
  //     const msgEl = document.createElement("div");
  //     const timeSpan = document.createElement("span");
  //     timeSpan.className = "text-xs text-gray-400 ml-2";
  //     timeSpan.innerText = ` ${formatTime(new Date())}`;

  //     if (sender === "user") {
  //       msgEl.className = "user-msg p-2 mb-2 text-right";
  //       msgEl.textContent = text;
  //       msgEl.appendChild(timeSpan);
  //     } else {
  //       msgEl.className = "bot-msg p-2 mb-2";
  //       msgEl.textContent = text;
  //       msgEl.appendChild(timeSpan);
  //     }

  //     chatBox.appendChild(msgEl);
  //     chatBox.scrollTop = chatBox.scrollHeight;
  //   }

  //   function sendQuickReply(text) {
  //     userInput.value = text;
  //     sendMessage();
  //   }

  //   return {
  //     initialize,
  //     setDoctorId,
  //     sendQuickReply,
  //   };
  // })();

  // function sendDoctorQuickReply(text) {
  //   DoctorChat.sendQuickReply(text);
  // }

  // function formatTime(date) {
  //   const h = String(date.getHours()).padStart(2, "0");
  //   const m = String(date.getMinutes()).padStart(2, "0");
  //   return `${h}:${m}`;
  // }

  // function closeSession() {
   
  //   alert("Session ended.");
  // }
