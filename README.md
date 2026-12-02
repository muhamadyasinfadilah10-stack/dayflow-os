# DAYFLOW OS Complete — Local Web MVP

Aplikasi personal + business management berbasis Flask, SQLite, scikit-learn. Tidak memakai LLM atau AI API eksternal.

## Fitur
- Dashboard command center
- Task management (prioritas, deadline, estimasi, status)
- Calendar & locked events
- Habit tracker + daily logs
- Goals + progress
- Project management
- Business CRM (daftar klien/leads)
- Pencatatan transaksi bisnis sederhana
- Notes & knowledge capture
- Focus session log
- Analytics ringkas
- AI assistant panel: estimasi durasi ML/DL dan rekomendasi urutan tugas
- Model training Random Forest (ML) + MLP Neural Network (deep learning)

## Jalankan (Windows)
Disarankan Python 3.11 atau 3.12.
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000

## Latih model
Buka menu AI Assistant dan tekan Train models, atau:
```powershell
python -c "from ml.engine import train_models; print(train_models())"
```

## Penting tentang ML/DL
Model awal memakai data sintetis untuk membuktikan pipeline berjalan. Nilai MAE dari data sintetis bukan ukuran akurasi untuk kehidupan nyata. Untuk personalisasi yang benar, kumpulkan data tugas anonim: kategori, prioritas, kompleksitas, estimasi, durasi aktual, energi, dan status; lakukan evaluasi train/test berdasarkan waktu. MLPRegressor adalah neural network feed-forward sederhana, bukan model deep learning skala besar.

## Batasan keamanan dan fitur
Ini masih local single-user prototype, belum production-ready. Belum ada login multi-user, cloud sync, Google Calendar OAuth, push notifications, autonomous background agent, atau auto-rescheduling. AI hanya memberi saran; tidak mengubah jadwal terkunci atau melakukan tindakan eksternal. Tambahkan auth, CSRF, audit trail, backups, secure secrets, dan testing sebelum deployment.
