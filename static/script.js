async function sendMessage(){

let input = document.getElementById("message")
let chatbox = document.getElementById("chatbox")

let message = input.value

if(message.trim() === "") return

chatbox.innerHTML += `<div class="user"><b>You:</b> ${message}</div>`

input.value=""

chatbox.innerHTML += `<div class="bot">Dyapa is thinking...</div>`

let response = await fetch("/chat",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({message:message})
})

let data = await response.json()

chatbox.lastChild.remove()

chatbox.innerHTML += `<div class="bot"><b>Dyapa:</b> ${data.response}</div>`

chatbox.scrollTop = chatbox.scrollHeight
}

document.getElementById("message")
.addEventListener("keypress",function(e){

if(e.key === "Enter"){
sendMessage()
}
})