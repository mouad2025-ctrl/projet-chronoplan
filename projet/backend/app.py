import io
from datetime import datetime
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
CORS(app)

# Configuration de la base de données SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modèles
class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam = db.Column(db.String(100), nullable=False)
    prof = db.Column(db.String(100), nullable=False)
    students = db.Column(db.Integer, nullable=False)
    def to_dict(self):
        return {"id": self.id, "exam": self.exam, "prof": self.prof, "students": self.students}

class Day(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(50), nullable=False, unique=True)
    def to_dict(self):
        return {"id": self.id, "day": self.day}

class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot = db.Column(db.String(50), nullable=False, unique=True)
    def to_dict(self):
        return {"id": self.id, "slot": self.slot}

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    cap = db.Column(db.Integer, nullable=False)
    def to_dict(self):
        return {"id": self.id, "name": self.name, "cap": self.cap}

class Surveillant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    def to_dict(self):
        return {"id": self.id, "name": self.name}

# Création des tables
with app.app_context():
    db.create_all()

@app.route("/api/reset", methods=["POST"])
def reset():
    db.session.query(Day).delete()
    db.session.query(Slot).delete()
    db.session.query(Room).delete()
    db.session.query(Surveillant).delete()
    db.session.commit()
    return jsonify({"message": "reset done"})

@app.route("/api/exams", methods=["GET"])
def get_exams():
    return jsonify([e.to_dict() for e in Exam.query.all()])

@app.route("/api/exams", methods=["POST"])
def add_exam():
    d = request.json
    exam = d.get("exam", "").strip()
    prof = d.get("prof", "").strip()
    students = int(d.get("students", 0))
    if not exam or not prof or students <= 0:
        return jsonify({"error": "données invalides"})
    new_exam = Exam(exam=exam, prof=prof, students=students)
    db.session.add(new_exam)
    db.session.commit()
    return jsonify({"message": "added"})

@app.route("/api/exams/<int:i>", methods=["DELETE"])
def delete_exam(i):
    exam = db.session.get(Exam, i)
    if exam:
        db.session.delete(exam)
        db.session.commit()
        return jsonify({"message": "deleted"})
    return jsonify({"error": "not found"})

@app.route("/api/days", methods=["GET"])
def get_days():
    return jsonify([d.to_dict() for d in Day.query.all()])

@app.route("/api/days", methods=["POST"])
def add_day():
    day_val = request.json.get("day", "").strip()
    if not day_val:
        return jsonify({"error": "jour invalide"})
    if Day.query.filter_by(day=day_val).first():
        return jsonify({"error": "jour existe déjà"})
    db.session.add(Day(day=day_val))
    db.session.commit()
    return jsonify({"message": "added"})

@app.route("/api/days/<int:i>", methods=["DELETE"])
def delete_day(i):
    day = db.session.get(Day, i)
    if day:
        db.session.delete(day)
        db.session.commit()
        return jsonify({"message": "deleted"})
    return jsonify({"error": "not found"})

@app.route("/api/slots", methods=["GET"])
def get_slots():
    return jsonify([s.to_dict() for s in Slot.query.all()])

@app.route("/api/slots", methods=["POST"])
def add_slot():
    slot_val = request.json.get("slot", "").strip()
    if not slot_val:
        return jsonify({"error": "créneau invalide"})
    if Slot.query.filter_by(slot=slot_val).first():
        return jsonify({"error": "créneau existe déjà"})
    db.session.add(Slot(slot=slot_val))
    db.session.commit()
    return jsonify({"message": "added"})

@app.route("/api/slots/<int:i>", methods=["DELETE"])
def delete_slot(i):
    slot = db.session.get(Slot, i)
    if slot:
        db.session.delete(slot)
        db.session.commit()
        return jsonify({"message": "deleted"})
    return jsonify({"error": "not found"})

@app.route("/api/rooms", methods=["GET"])
def get_rooms():
    return jsonify([r.to_dict() for r in Room.query.all()])

@app.route("/api/rooms", methods=["POST"])
def add_room():
    d = request.json
    name = d.get("name", "").strip()
    cap = int(d.get("cap", 0))
    if not name or cap <= 0:
        return jsonify({"error": "salle invalide"})
    if Room.query.filter_by(name=name).first():
        return jsonify({"error": "salle existe déjà"})
    db.session.add(Room(name=name, cap=cap))
    db.session.commit()
    return jsonify({"message": "added"})

@app.route("/api/rooms/<int:i>", methods=["DELETE"])
def delete_room(i):
    room = db.session.get(Room, i)
    if room:
        db.session.delete(room)
        db.session.commit()
        return jsonify({"message": "deleted"})
    return jsonify({"error": "not found"})

@app.route("/api/surveillants", methods=["GET"])
def get_surveillants():
    return jsonify([s.to_dict() for s in Surveillant.query.all()])

@app.route("/api/surveillants", methods=["POST"])
def add_surveillant():
    name = request.json.get("name", "").strip()
    if not name:
        return jsonify({"error": "nom invalide"})
    if Surveillant.query.filter_by(name=name).first():
        return jsonify({"error": "surveillant existe déjà"})
    db.session.add(Surveillant(name=name))
    db.session.commit()
    return jsonify({"message": "added"})

@app.route("/api/surveillants/<int:i>", methods=["DELETE"])
def delete_surveillant(i):
    surv = db.session.get(Surveillant, i)
    if surv:
        db.session.delete(surv)
        db.session.commit()
        return jsonify({"message": "deleted"})
    return jsonify({"error": "not found"})

@app.route("/generate", methods=["POST"])
def generate():
    exams = [e.to_dict() for e in Exam.query.all()]
    days = [d.day for d in Day.query.all()]
    slots = [s.slot for s in Slot.query.all()]
    rooms = [{"name": r.name, "cap": r.cap} for r in Room.query.all()]
    surveillants = [s.name for s in Surveillant.query.all()]

    if not exams or not days or not slots or not rooms or not surveillants:
        return jsonify({"error": "données manquantes"})

    n = len(exams)
    graph = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if exams[i]["prof"] == exams[j]["prof"]:
                graph[i].add(j)
                graph[j].add(i)

    colors = [(d, s) for d in days for s in slots]
    slot_usage = {c: 0 for c in colors}
    
    # Optimisation: Trier les examens par complexité (degré dans le graphe) puis par taille
    sorted_exam_indices = sorted(range(n), key=lambda x: (len(graph[x]), exams[x]["students"]), reverse=True)

    def assign_rooms(students, day, slot):
        busy = set(r["room"] for r in current_result if r["day"] == day and r["slot"] == slot)
        available = [r for r in rooms if r["name"] not in busy]
        
        # 1. Privilégier la plus petite salle capable d'accueillir tous les étudiants
        available_sorted = sorted(available, key=lambda r: r["cap"])
        for room in available_sorted:
            if room["cap"] >= students:
                return [{"room": room["name"], "count": students}]
                
        # 2. Si division nécessaire, utiliser les plus grandes salles pour minimiser les surveillants
        available_largest = sorted(available, key=lambda r: r["cap"], reverse=True)
        remaining = students
        assigned = []
        for room in available_largest:
            if remaining <= 0:
                break
            take = min(remaining, room["cap"])
            remaining -= take
            assigned.append({"room": room["name"], "count": take})
            
        if remaining > 0:
            return None
        return assigned

    def assign_surveillants(day, slot, count, current_prof):
        busy_surv = set(r["surveillant"] for r in current_result if r["day"] == day and r["slot"] == slot)
        busy_profs = set(r["prof"] for r in current_result if r["day"] == day and r["slot"] == slot)
        busy_profs.add(current_prof) # Le prof de l'examen ne peut pas surveiller
        
        available = [s for s in surveillants if s not in busy_surv and s not in busy_profs]
        if len(available) < count:
            return None
        return available[:count]

    def color_is_valid(exam_index, day, slot):
        # Le prof a-t-il déjà un examen sur ce créneau ?
        for neighbor in graph[exam_index]:
            if neighbor in color_assignment:
                if color_assignment[neighbor] == (day, slot):
                    return False
                    
        # Le prof est-il assigné comme surveillant ailleurs sur ce créneau ?
        prof = exams[exam_index]["prof"]
        for row in current_result:
            if row["day"] == day and row["slot"] == slot and row["surveillant"] == prof:
                return False
                
        return True

    color_assignment = {}
    current_result = []

    def backtrack(idx_in_sorted):
        if idx_in_sorted == n:
            return True
            
        i = sorted_exam_indices[idx_in_sorted]
        exam = exams[i]
        students = exam["students"]
        
        # Load balancing: répartir les examens uniformément sur tous les jours/créneaux
        sorted_colors = sorted(colors, key=lambda c: slot_usage[c])
        
        for day, slot in sorted_colors:
            if not color_is_valid(i, day, slot):
                continue
                
            assigned_rooms = assign_rooms(students, day, slot)
            if assigned_rooms is None:
                continue
                
            assigned_survs = assign_surveillants(day, slot, len(assigned_rooms), exam["prof"])
            if assigned_survs is None:
                continue
                
            color_assignment[i] = (day, slot)
            slot_usage[(day, slot)] += 1
            
            rows_added = len(assigned_rooms)
            for idx, a in enumerate(assigned_rooms):
                current_result.append({
                    "exam": exam["exam"],
                    "prof": exam["prof"],
                    "students": a["count"],
                    "day": day,
                    "slot": slot,
                    "room": a["room"],
                    "surveillant": assigned_survs[idx]
                })
                
            if backtrack(idx_in_sorted + 1):
                return True
                
            del color_assignment[i]
            slot_usage[(day, slot)] -= 1
            for _ in range(rows_added):
                current_result.pop()
                
        return False

    if backtrack(0):
        return jsonify(current_result)
    else:
        return jsonify({
            "error": "Aucune solution — ajoutez plus de jours, créneaux, salles ou surveillants"
        })

@app.route("/generate-pdf", methods=["POST"])
def generate_pdf():
    req_data = request.json
    data = req_data.get("schedule", [])
    if not data:
        return jsonify({"error": "Aucune donnée à exporter"}), 400

    # Extraire les jours et créneaux uniques
    days = list(dict.fromkeys(item['day'] for item in data))
    slots = list(dict.fromkeys(item['slot'] for item in data))

    # Construire les données du tableau
    table_data = [["Horaires"] + days]
    
    subject_colors = {}
    color_palette = ["#E6F1FB", "#EEEDFE", "#FAEEDA", "#E8F5E9", "#FFF9C4", "#FFCCBC", "#E1BEE7"]
    c_idx = 0
    cell_colors = [] # Pour stocker les couleurs des cellules

    for row_idx, slot in enumerate(slots, start=1):
        row = [slot]
        for col_idx, day in enumerate(days, start=1):
            exams_in_slot = [e for e in data if e['day'] == day and e['slot'] == slot]
            if exams_in_slot:
                cell_text = "\n".join([f"{e['exam']} ({e['room']})" for e in exams_in_slot])
                row.append(cell_text)
                
                # Attribuer une couleur à la première matière du créneau
                first_subj = exams_in_slot[0]['exam']
                if first_subj not in subject_colors:
                    subject_colors[first_subj] = color_palette[c_idx % len(color_palette)]
                    c_idx += 1
                cell_colors.append((col_idx, row_idx, subject_colors[first_subj]))
            else:
                row.append("")
        table_data.append(row)

    # Génération du PDF en mémoire
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    
    styles = getSampleStyleSheet()
    elements = []
    
    # Titre et date
    title = Paragraph("Emploi du Temps des Examens", styles['Title'])
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    date_p = Paragraph(f"Généré le: {date_str}", styles['Normal'])
    
    elements.append(title)
    elements.append(Spacer(1, 10))
    elements.append(date_p)
    elements.append(Spacer(1, 20))
    
    # Style du tableau (Bordures propres, header, etc.)
    t = Table(table_data)
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#333333")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor("#f0f0f0")),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ])
    
    # Appliquer les couleurs de fond aux matières
    for col, row, color in cell_colors:
        style.add('BACKGROUND', (col, row), (col, row), colors.HexColor(color))

    t.setStyle(style)
    elements.append(t)
    
    doc.build(elements)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name="emploi_du_temps_examens.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)