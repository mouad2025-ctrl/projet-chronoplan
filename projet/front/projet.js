function showSection(name) {
  ['home','about','contact'].forEach(s => {
    document.getElementById(s).style.display = s === name ? 'flex' : 'none';
  });
}

function startApp() {
  document.getElementById('page0').style.display = 'none';
  document.getElementById('navbar').style.display = 'none';
  document.getElementById('page1').style.display = 'block';
}

let page1 = document.getElementById("page1");
let page2 = document.getElementById("page2");
let page3 = document.getElementById("page3");
let page4 = document.getElementById("page4");
let currentScheduleData = null;

async function add() {
    let examInp     = document.getElementById("exam");
    let profInp     = document.getElementById("prof");
    let studentsInp = document.getElementById("students");

    let exam     = examInp.value.trim();
    let prof     = profInp.value.trim();
    let students = parseInt(studentsInp.value);

    if (exam === "" || prof === "" || isNaN(students) || students <= 0) {
        alert("Entrer tous les éléments correctement");
        return;
    }

    let res  = await fetch("http://127.0.0.1:5000/api/exams", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ exam, prof, students })
    });
    let data = await res.json();

    if (data.error) {
        alert(data.error);
    } else {
        examInp.value     = "";
        profInp.value     = "";
        studentsInp.value = "";
        showExams();
    }
}

async function showExams() {
    let res  = await fetch("http://127.0.0.1:5000/api/exams");
    let data = await res.json();

    let list = document.getElementById("list");
    list.innerHTML = "";

    data.forEach((e) => {
        let li  = document.createElement("li");
        li.textContent = e.exam + " - " + e.prof + " - " + e.students + " étudiants";
        let btn = document.createElement("button");
        btn.textContent = "Delete";
        btn.onclick = async function () {
            await fetch(`http://127.0.0.1:5000/api/exams/${e.id}`, { method: "DELETE" });
            showExams();
        };
        li.appendChild(btn);
        list.appendChild(li);
    });
}

async function goToPage2() {
    let res  = await fetch("http://127.0.0.1:5000/api/exams");
    let data = await res.json();

    if (data.length !== 0) {
        page1.style.display = "none";
        page2.style.display = "block";
        showResume();
    } else {
        alert("Entrez au moins un examen avant de continuer");
    }
}


async function showResume() {
    let res  = await fetch("http://127.0.0.1:5000/api/exams");
    let data = await res.json();

    let resume = document.getElementById("resume");
    resume.innerHTML = "";

    data.forEach((e, i) => {
        let li = document.createElement("li");
        li.textContent = (i + 1) + " / " + e.exam + " - " + e.prof + " - " + e.students + " étudiants";
        resume.appendChild(li);
    });
}

function backToPage1() {
    page1.style.display = "block";
    page2.style.display = "none";
}

async function confirmExams() {
    await fetch("http://127.0.0.1:5000/api/reset",{
        method: "POST"
    });
    alert("Examens confirmés ! Vous pouvez maintenant ajouter les parametres.");
    goToPage3();
}

function goToPage3() {
    page2.style.display = "none";
    page3.style.display = "block";
}

function backToPage2() {
    page3.style.display = "none";
    page2.style.display = "block";
}


async function addDay() {
    let day = document.getElementById("dayinp").value;
    if (day === "") { alert("Entrer un jour"); return; }
    let res  = await fetch("http://127.0.0.1:5000/api/days", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ day })
    });
    let data = await res.json();
    if (data.error) { alert(data.error); } else { renderDays(); }
}

async function renderDays() {
    let res  = await fetch("http://127.0.0.1:5000/api/days");
    let days = await res.json();
    let dayList = document.getElementById("dayList");
    dayList.innerHTML = "";
    days.forEach((d) => {
        let li  = document.createElement("li");
        li.textContent = d.day;
        let btn = document.createElement("button");
        btn.textContent = "X";
        btn.onclick = async () => {
            await fetch(`http://127.0.0.1:5000/api/days/${d.id}`, { method: "DELETE" });
            renderDays();
        };
        li.appendChild(btn);
        dayList.appendChild(li);
    });
}

async function addSlot() {
    let slot = document.getElementById("slot").value.trim();
    if (slot === "") { alert("Entrer un créneau"); return; }
    let res  = await fetch("http://127.0.0.1:5000/api/slots", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slot })
    });
    let data = await res.json();
    if (data.error) { alert(data.error); } else { renderSlots(); }
}

async function renderSlots() {
    let res   = await fetch("http://127.0.0.1:5000/api/slots");
    let slots = await res.json();
    let slotList = document.getElementById("slotList");
    slotList.innerHTML = "";
    slots.forEach((s) => {
        let li  = document.createElement("li");
        li.textContent = s.slot;
        let btn = document.createElement("button");
        btn.textContent = "X";
        btn.onclick = async () => {
            await fetch(`http://127.0.0.1:5000/api/slots/${s.id}`, { method: "DELETE" });
            renderSlots();
        };
        li.appendChild(btn);
        slotList.appendChild(li);
    });
}

async function addRooms() {
    let name = document.getElementById("name").value.trim();
    let cap  = document.getElementById("cap").value;
    if (name === "" || cap <= 0) { alert("Éléments non valides"); return; }
    let res  = await fetch("http://127.0.0.1:5000/api/rooms", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, cap })
    });
    let data = await res.json();
    if (data.error) {
        alert(data.error);
    } else {
        document.getElementById("name").value = "";
        document.getElementById("cap").value  = "";
        renderRooms();
    }
}

async function renderRooms() {
    let res   = await fetch("http://127.0.0.1:5000/api/rooms");
    let rooms = await res.json();
    let list  = document.getElementById("roomList");
    list.innerHTML = "";
    rooms.forEach((r) => {
        let li  = document.createElement("li");
        let btn = document.createElement("button");
        li.textContent = r.name + " - " + r.cap + " places";
        btn.textContent = "X";
        btn.onclick = async () => {
            await fetch(`http://127.0.0.1:5000/api/rooms/${r.id}`, { method: "DELETE" });
            renderRooms();
        };
        li.appendChild(btn);
        list.appendChild(li);
    });
}

async function addSurveillant() {
    let name = document.getElementById("surveillantInp").value.trim();
    if (name === "") { alert("Entrer un nom"); return; }
    let res  = await fetch("http://127.0.0.1:5000/api/surveillants", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name })
    });
    let data = await res.json();
    if (data.error) {
        alert(data.error);
    } else {
        document.getElementById("surveillantInp").value = "";
        renderSurveillants();
    }
}

async function renderSurveillants() {
    let res          = await fetch("http://127.0.0.1:5000/api/surveillants");
    let surveillants = await res.json();
    let list         = document.getElementById("surveillantList");
    list.innerHTML   = "";
    surveillants.forEach((s) => {
        let li  = document.createElement("li");
        let btn = document.createElement("button");
        li.textContent  = s.name;
        btn.textContent = "X";
        btn.onclick = async () => {
            await fetch(`http://127.0.0.1:5000/api/surveillants/${s.id}`, { method: "DELETE" });
            renderSurveillants();
        };
        li.appendChild(btn);
        list.appendChild(li);
    });
}

function backToPage3() {
    page3.style.display = "block";
    page4.style.display = "none";
}

async function goToPage4() {
    let [daysRes, slotsRes, roomsRes, survRes] = await Promise.all([
        fetch("http://127.0.0.1:5000/api/days"),
        fetch("http://127.0.0.1:5000/api/slots"),
        fetch("http://127.0.0.1:5000/api/rooms"),
        fetch("http://127.0.0.1:5000/api/surveillants")
    ]);
    let days         = await daysRes.json();
    let slots        = await slotsRes.json();
    let rooms        = await roomsRes.json();
    let surveillants = await survRes.json();

    if (days.length === 0 || slots.length === 0 || rooms.length === 0 || surveillants.length === 0) {
        alert("Veuillez remplir tous les paramètres (jours, créneaux, salles, surveillants)");
        return;
    }

    page4.style.display = "block";
    page3.style.display = "none";

    try {
        const res  = await fetch("http://127.0.0.1:5000/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({})
        });
        const data = await res.json();
        currentScheduleData = data;

        if (data.error) {
            alert("Impossible de générer le tableau : " + data.error);
            return;
        }

        const tbody = document.getElementById("resultTable");
        tbody.innerHTML = "";

        data.forEach(e => {
            let tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${e.exam}</td>
                <td>${e.prof}</td>
                <td>${e.day}</td>
                <td>${e.slot}</td>
                <td>${e.room}</td>
                <td>${e.students}</td>
                <td>${e.surveillant}</td>
            `;
            tbody.appendChild(tr);
        });

    } catch (err) {
        console.error(err);
        alert("Erreur serveur");
    }
}

async function downloadPDF() {
    if (!currentScheduleData || currentScheduleData.length === 0) {
        alert("Aucun emploi du temps à télécharger.");
        return;
    }

    const btn = document.getElementById("btnDownloadPdf");
    const status = document.getElementById("pdfStatus");
    
    // UI Feedback: Génération en cours
    btn.textContent = "Génération en cours...";
    btn.disabled = true;
    status.textContent = "";
    status.style.color = "black";

    try {
        const res = await fetch("http://127.0.0.1:5000/generate-pdf", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ schedule: currentScheduleData })
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.error || "Erreur lors de la génération du PDF");
        }

        // Récupérer le fichier PDF (blob)
        const blob = await res.blob();
        
        // Créer un lien pour le téléchargement
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.style.display = "none";
        a.href = url;
        
        // Extraction du nom du fichier s'il est dans les headers, sinon nom par défaut
        let filename = "emploi_du_temps_examens.pdf";
        const contentDisposition = res.headers.get('Content-Disposition');
        if (contentDisposition && contentDisposition.includes('filename=')) {
            filename = contentDisposition.split('filename=')[1].split(';')[0].replace(/"/g, '');
        }
        
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        
        // Nettoyage
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        // UI Feedback: Succès
        status.textContent = "✅ PDF téléchargé avec succès !";
        status.style.color = "green";
    } catch (err) {
        console.error(err);
        status.textContent = "❌ " + err.message;
        status.style.color = "red";
    } finally {
        // Restaurer le bouton
        btn.textContent = "⬇ Télécharger PDF";
        btn.disabled = false;
    }
}