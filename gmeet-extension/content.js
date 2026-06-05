console.log(">>> [SignTalk Bridge] Waiting for translation text...");

// 1. Setup the UI Widget Overlay Box Frame inside Google Meet
const uiPanel = document.createElement('div');
uiPanel.id = 'signtalk-accessibility-panel';
uiPanel.innerHTML = `
    <div style="padding:15px; font-family:'Roboto',sans-serif; color:white; font-size:14px;">
        <h3 style="margin:0 0 10px 0; color:#4285F4; border-bottom:1px solid #5f6368; padding-bottom:5px;">SignTalk AI Assist</h3>
        <p style="font-size:11px; color:#bdc1c6; margin:0 0 15px 0;">Status: Ready to Stream</p>
        <div style="background:#202124; border-radius:8px; padding:12px; min-height:60px; border:1px solid #5f6368;">
            <span style="font-size:10px; text-transform:uppercase; color:#80868b; display:block; margin-bottom:4px;">Translated Voice Phrase</span>
            <div id="signtalk-output" style="font-size:18px; font-weight:bold; color:#34A853;">Waiting for text...</div>
        </div>
    </div>
`;

Object.assign(uiPanel.style, {
    position: 'fixed', top: '80px', right: '20px', width: '280px',
    backgroundColor: '#2d2e31', boxShadow: '0px 4px 16px rgba(0,0,0,0.4)',
    borderRadius: '12px', zIndex: '9999', border: '1px solid #3c4043'
});
document.body.appendChild(uiPanel);

// 2. Listen for messages sent from our independent app tab
window.addEventListener("message", (event) => {
    if (event.data && event.data.type === "SIGNTALK_TEXT") {
        const word = event.data.text;
        console.log(">>> Received data word:", word);
        
        document.getElementById('signtalk-output').innerText = word;
        
        // Trigger local Web Speech synthesis out loud
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(word);
            window.speechSynthesis.speak(utterance);
        }
    }
});