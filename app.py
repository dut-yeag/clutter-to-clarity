from flask import Flask, request, jsonify, render_template_string
from schedule_logic import parse_schedule_text
import os

app = Flask(__name__)

# FIX 1: Removed 'app.json.sort_keys = False' to prevent crashes on older Flask versions.
# The Frontend JS handles the sorting (Mon-Sun) so this is not needed.

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Intelligent Schedule Reformatter</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>

    <style>
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; }
        ::-webkit-scrollbar-thumb { background: #c1c1c1; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #a8a8a8; }
        .fade-in { animation: fadeIn 0.3s ease-in-out; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }
        
        /* --- STABILITY FIXES --- */
        
        .icon-text-row { 
            display: flex; 
            align-items: center; 
            gap: 0.5rem; 
            line-height: 1; 
        }

        /* FIX 2: TABLE LAYOUT STRATEGY 
           This forces the text to be vertically centered in a way html2canvas cannot mess up. */
        .badge-box { 
            display: table;             /* Acts like a table */
            width: auto;
            min-width: 4rem;
            height: 22px;               /* Fixed Height */
            border-spacing: 0;
            border-radius: 4px; 
            overflow: hidden;
        }

        .badge-text-content {
            display: table-cell;        /* Acts like a cell */
            vertical-align: middle;     /* Perfect vertical center */
            text-align: center;         /* Perfect horizontal center */
            font-weight: 700; 
            font-size: 0.70rem; 
            line-height: 1;
            padding: 0 8px;
            white-space: nowrap;
        }
    </style>
</head>
<body class="bg-gray-100 font-sans text-gray-800 min-h-screen p-4">

    <div class="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6 h-[90vh]">
        
        <!-- LEFT COLUMN -->
        <div class="bg-white rounded-xl shadow-lg p-6 flex flex-col h-full">
            <div class="flex items-center justify-between mb-6">
                <h1 class="text-xl font-bold text-red-900 flex items-center gap-2">
                    <i data-lucide="file-text" class="w-5 h-5 text-red-700"></i>
                    Input Data
                </h1>
                <button onclick="handleReformat()" class="bg-red-700 hover:bg-red-800 text-white px-4 py-2 rounded-lg flex items-center gap-2 transition-colors text-sm font-medium shadow-sm">
                    <i data-lucide="refresh-cw" class="w-3.5 h-3.5"></i>
                    Reformat
                </button>
            </div>

            <div class="bg-blue-50 border-l-4 border-blue-400 p-4 mb-4 text-xs text-blue-700 rounded-r">
                <p class="font-bold mb-1">Instructions:</p>
                <ul class="list-disc list-inside space-y-1">
                    <li>Paste your schedule text below.</li>
                    <li>Ensure columns are separated by <strong>TABS</strong> (not spaces).</li>
                    <li>Click <strong>Reformat</strong> to generate the visual schedule.</li>
                </ul>
            </div>

            <textarea id="input-text" class="flex-1 w-full p-4 bg-gray-50 border border-gray-300 rounded-lg font-mono text-xs leading-relaxed focus:ring-2 focus:ring-red-500 focus:border-transparent resize-none whitespace-pre outline-none" placeholder="Paste schedule text here..." spellcheck="false">CS0011\tMOBILE PROGRAMMING\tTN39\t3\tS / W\t11:00-12:50 / 11:00-12:50\tF609 / F1209
CS0016\tNETWORK AND COMMUNICATIONS 2A\tTN39\t3\tF / W\t09:00-10:50 / 07:00-09:50\tONLINE / F1204
CS0019\tMODELING AND SIMULATION\tTN39\t3\tF / T\t15:00-16:50 / 15:00-16:50\tONLINE / ONLINE
CS0025\tSOFTWARE ENGINEERING 1\tTN39\t3\tF / T\t17:00-18:50 / 17:00-18:50\tONLINE / ONLINE
CS0046\tCS ELECTIVE - COMPUTER GRAPHICS AND VISUAL COMPUTING\tTN39\t3\tS / TH\t17:00-18:50 / 17:00-18:50\tF1202 / F505
CS0053\tCS SPECIALIZATION 2 - PROGRAMMING TOOLS AND TECHNIQUES\tTN39\t3\tS / TH\t13:00-14:50 / 13:00-14:50\tF706 / E603
GED0075\tLINEAR ALGEBRA\tTN25\t3\tF / T\t07:00-08:50 / 07:00-08:50\tONLINE / ONLINE</textarea>

            <div id="error-box" class="hidden mt-4 p-3 bg-red-50 text-red-700 border border-red-200 rounded-lg flex items-center gap-2 text-xs">
                <i data-lucide="alert-circle" class="w-4 h-4 flex-shrink-0"></i>
                <span id="error-msg"></span>
            </div>
        </div>

        <!-- RIGHT COLUMN -->
        <div class="lg:col-span-2 flex flex-col h-full">
            <div class="bg-white rounded-t-xl shadow-sm border-b border-gray-200 p-4 flex justify-between items-center sticky top-0 z-20">
                <h2 class="text-xl font-bold text-gray-800 flex items-center gap-2">
                    <i data-lucide="calendar" class="w-5 h-5 text-red-700"></i>
                    Reformatted Schedule
                </h2>
                <button id="download-btn" onclick="handleDownload()" class="hidden text-gray-600 hover:text-red-700 hover:bg-red-50 px-3 py-1.5 rounded-lg transition-colors flex items-center gap-2 text-sm border border-gray-200">
                    <i data-lucide="download" class="w-4 h-4"></i>
                    Download Image
                </button>
            </div>

            <div id="schedule-container" class="bg-white lg:rounded-b-xl shadow-lg overflow-y-auto flex-1 p-2 bg-white">
                <div class="flex flex-col items-center justify-center h-full text-gray-400 pb-20">
                     <i data-lucide="calendar" class="w-20 h-20 mb-4 opacity-10"></i>
                     <p class="text-sm">Click 'Reformat' to generate schedule.</p>
                </div>
            </div>
        </div>
    </div>

    <script>
        lucide.createIcons();

        async function handleReformat() {
            const text = document.getElementById('input-text').value;
            const errorBox = document.getElementById('error-box');
            errorBox.classList.add('hidden');

            try {
                const response = await fetch('/api/v1/reformat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ scheduleText: text })
                });

                if (!response.ok) throw new Error("Server Error");
                const data = await response.json();
                
                if (Object.keys(data).length === 0) {
                    throw new Error("Could not parse schedule. Check tabs/format.");
                }

                renderSchedule(data);
                document.getElementById('download-btn').classList.remove('hidden');

            } catch (err) {
                document.getElementById('error-msg').textContent = err.message;
                errorBox.classList.remove('hidden');
            }
        }

        function renderSchedule(data) {
            const container = document.getElementById('schedule-container');
            container.innerHTML = '<div class="space-y-6 p-4" id="capture-target"></div>';
            const wrapper = container.firstChild;

            const dayOrderMap = {
                'Monday': 1, 'Tuesday': 2, 'Wednesday': 3, 'Thursday': 4,
                'Friday': 5, 'Saturday': 6, 'Sunday': 7
            };

            const sortedDays = Object.keys(data).sort((a, b) => {
                const orderA = dayOrderMap[a] || 99;
                const orderB = dayOrderMap[b] || 99;
                return orderA - orderB;
            });

            sortedDays.forEach(day => {
                const events = data[day];
                const card = document.createElement('div');
                card.className = 'rounded-xl overflow-hidden shadow-md border border-gray-200 bg-white fade-in mb-6';
                
                card.innerHTML = `
                    <div class="bg-[#8B2E2E] text-white py-2 px-6 text-center font-bold text-lg tracking-wide shadow-sm">
                        ${day}
                    </div>
                    <div class="divide-y divide-gray-100 event-list"></div>
                `;

                const list = card.querySelector('.event-list');
                events.forEach(event => {
                    const isOnline = event.room.includes('ONLINE');
                    const badgeColor = isOnline ? 'bg-blue-100 text-blue-700' : 'bg-orange-100 text-orange-800';
                    
                    const eventRow = document.createElement('div');
                    
                    // Use Flexbox Row for main layout
                    eventRow.className = 'flex flex-row items-center gap-4 p-4 hover:bg-red-50 transition-colors group';
                    
                    eventRow.innerHTML = `
                        <!-- LEFT COLUMN: Fixed Width -->
                        <div class="w-40 flex-shrink-0 flex flex-col gap-2">
                            <div class="icon-text-row">
                                <!-- TABLE BADGE STRUCTURE -->
                                <div class="badge-box ${badgeColor}">
                                    <div class="badge-text-content">${event.room}</div>
                                </div>
                            </div>
                            <div class="icon-text-row text-gray-500 text-xs font-medium">
                                <i data-lucide="clock" class="w-3 h-3"></i>
                                <span>${event.timeRange}</span>
                            </div>
                        </div>
                        
                        <!-- RIGHT COLUMN -->
                        <div class="flex-1">
                            <h3 class="text-base font-bold text-gray-800 leading-tight group-hover:text-[#8B2E2E] transition-colors">
                                ${event.title}
                            </h3>
                            <div class="flex flex-wrap items-center gap-2 mt-1">
                                <div class="badge-box text-indigo-600 bg-indigo-50 border border-indigo-100">
                                    <div class="badge-text-content">${event.courseCode}</div>
                                </div>
                                <span class="text-gray-300 text-xs">•</span>
                                <div class="badge-box text-teal-600 bg-teal-50 border border-teal-100">
                                    <div class="badge-text-content">${event.section}</div>
                                </div>
                            </div>
                        </div>
                    `;
                    list.appendChild(eventRow);
                });
                wrapper.appendChild(card);
            });
            lucide.createIcons();
        }

        function handleDownload() {
            const target = document.getElementById('capture-target');
            if (!target) return;

            html2canvas(target, {
                scale: 5, // Increase scale to 5 for massive mobile clarity
                backgroundColor: '#ffffff',
                useCORS: true,
                windowWidth: 1200, 
                
                onclone: (clonedDoc) => {
                    const clonedTarget = clonedDoc.getElementById('capture-target');
                    
                    const animatedElements = clonedTarget.querySelectorAll('.fade-in');
                    animatedElements.forEach(el => el.classList.remove('fade-in'));

                    clonedTarget.style.width = "1000px"; 
                    clonedTarget.style.padding = "40px";
                    clonedTarget.style.height = "auto";

                    // --- MOBILE READABILITY BOOST ---
                    // Increase font sizes specifically for the download image
                    
                    // 1. Boost Course Title
                    const titles = clonedTarget.querySelectorAll('h3');
                    titles.forEach(t => t.style.fontSize = '1.25rem'); 

                    // 2. Boost Time Text
                    const timeText = clonedTarget.querySelectorAll('.text-gray-500');
                    timeText.forEach(t => t.style.fontSize = '0.9rem'); 

                    // 3. Boost Badges
                    const badgeText = clonedTarget.querySelectorAll('.badge-text-content');
                    badgeText.forEach(b => b.style.fontSize = '0.85rem'); 
                    
                    // 4. Resize Badge Boxes to fit larger text
                    const badgeBoxes = clonedTarget.querySelectorAll('.badge-box');
                    badgeBoxes.forEach(box => {
                        box.style.height = '28px'; // Increase height
                        box.style.minWidth = '5rem'; // Increase width
                    });
                }
            }).then(canvas => {
                const link = document.createElement('a');
                link.download = 'my-schedule-mobile.png';
                link.href = canvas.toDataURL('image/png', 1.0);
                link.click();
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/v1/reformat', methods=['POST'])
def reformat_api():
    data = request.get_json()
    raw_text = data.get('scheduleText', '')
    structured_data = parse_schedule_text(raw_text)
    return jsonify(structured_data)

if __name__ == '__main__':
    print("Starting Final App at http://127.0.0.1:5000")
    app.run(debug=True)