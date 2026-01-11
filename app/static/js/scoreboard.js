class PickleballGame {
    constructor() {
        this.scores = { A: 0, B: 0 };
        this.sets = { A: 0, B: 0 };
        this.servingTeam = 'A'; // 'A' or 'B'
        this.serverNumber = 1; // 1 or 2 (start at 2 for first serve in side-out usually, or rule dependent)

        // Settings
        this.targetScore = 11;
        this.mode = 'side_out'; // 'side_out' or 'rally'
        this.winBy = 2;

        // Init
        this.bindEvents();
        this.resetGame();
    }

    resetGame() {
        this.scores = { A: 0, B: 0 };
        this.servingTeam = 'A'; // Usually starts with right side
        // In standard side-out, first server is often "Start at 0-0-2" or "0-0-Start"
        // Let's implement standard rule: First serve is uniquely Player 2 (or 1 server only exception for start)
        // For simplicity: Start Server 2. 
        this.serverNumber = 2;

        this.updateUI();
    }

    bindEvents() {
        document.getElementById('resetGameBtn').addEventListener('click', () => this.resetGame());
        // Inputs
        document.getElementById('targetScore').addEventListener('change', (e) => this.targetScore = parseInt(e.target.value));
        document.getElementById('scoringMode').addEventListener('change', (e) => this.mode = e.target.value);

        // Excel Upload
        document.getElementById('excelInput').addEventListener('change', (e) => this.handleFileUpload(e));
    }

    async handleFileUpload(event) {
        const file = event.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/upload_excel', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();

            if (result.status === 'success') {
                const data = result.data;
                if (data.teamA) document.getElementById('teamAName').value = data.teamA;
                if (data.teamB) document.getElementById('teamBName').value = data.teamB;
                if (data.targetScore) {
                    this.targetScore = data.targetScore;
                    document.getElementById('targetScore').value = data.targetScore;
                }
                alert('Đã nhập dữ liệu từ Excel!');
            } else {
                alert('Lỗi nhập Excel: ' + result.message);
            }
        } catch (error) {
            console.error('Upload Error:', error);
            alert('Lỗi kết nối khi upload Excel');
        }
    }

    adjustScore(team, delta) {
        if (delta > 0) {
            this.handlePoint(team);
        } else {
            // Simple undo/correction logic (basic)
            if (this.scores[team] > 0) this.scores[team]--;
            this.updateUI();
        }
    }

    handlePoint(team) {
        if (this.mode === 'side_out') {
            if (team === this.servingTeam) {
                // Scoring Team is Serving -> Point!
                this.scores[team]++;
                // Check Win
                this.checkWin(team);
                // Switch Server sides (Player 1 left/right valid logic would require tracking player positions)
                // For simple scoreboard, we just increment score.
            } else {
                // Receiving Team Wins Rally -> Side Out Logic
                this.handleSideOut();
            }
        } else {
            // Rally Scoring: Point every rally
            this.scores[team]++;
            this.checkWin(team);
            if (team !== this.servingTeam) {
                // Rotate Inter-team server logic if needed, or just switch serving team
                this.servingTeam = team;
                this.serverNumber = 1; // Reset to 1st server
            }
        }
        this.updateUI();
    }

    handleSideOut() {
        // Current rule: 
        // If Server 1 loses, goes to Server 2.
        // If Server 2 loses, Side Out to other team (Server 1).

        // EXCEPTION: First serve of game is often "Server 2" (Start 0-0-2).

        if (this.serverNumber === 1) {
            this.serverNumber = 2;
        } else {
            // Side Out
            this.sideOut();
        }
    }

    sideOut() {
        this.servingTeam = this.servingTeam === 'A' ? 'B' : 'A';
        this.serverNumber = 1;
    }

    switchSides() {
        // Just purely visual swap of names/scores? Or logic swap?
        // Usually for changing ends of court.
        const nameA = document.getElementById('teamAName').value;
        const nameB = document.getElementById('teamBName').value;
        const scoreA = this.scores.A;
        const scoreB = this.scores.B;

        // Swap Data
        this.scores.A = scoreB;
        this.scores.B = scoreA;
        // Names should probably stay with team logic, just swap display.
        // But simpler: just swap values
        document.getElementById('teamAName').value = nameB;
        document.getElementById('teamBName').value = nameA;

        // Swap serving team
        this.servingTeam = this.servingTeam === 'A' ? 'B' : 'A';

        this.updateUI();
    }

    checkWin(team) {
        const score = this.scores[team];
        const opponent = team === 'A' ? 'B' : 'A';
        const oppScore = this.scores[opponent];

        if (score >= this.targetScore && (score - oppScore) >= this.winBy) {
            // Set Won
            alert(`${team} Wins the Set!`);
            this.sets[team]++;
            this.resetGame(); // Next set
        }
    }

    updateUI() {
        document.getElementById('scoreA').textContent = this.scores.A;
        document.getElementById('scoreB').textContent = this.scores.B;
        document.getElementById('setsA').textContent = this.sets.A;
        document.getElementById('setsB').textContent = this.sets.B;

        // Server Logic
        document.getElementById('serverNum').textContent = this.serverNumber;

        // Highlight Serving Team
        document.getElementById('teamA').classList.toggle('serving', this.servingTeam === 'A');
        document.getElementById('teamB').classList.toggle('serving', this.servingTeam === 'B');

        document.getElementById('serverIndicatorA').style.display = this.servingTeam === 'A' ? 'block' : 'none';
        document.getElementById('serverIndicatorB').style.display = this.servingTeam === 'B' ? 'block' : 'none';

        // Game Info Text
        const serveText = `${this.scores[this.servingTeam]} - ${this.scores[this.servingTeam === 'A' ? 'B' : 'A']} - ${this.serverNumber}`;
        document.getElementById('gameStatus').textContent = `Call: ${serveText}`;
    }

    async saveMatch() {
        const payload = {
            teamA: document.getElementById('teamAName').value,
            teamB: document.getElementById('teamBName').value,
            scoreA: this.scores.A,
            scoreB: this.scores.B,
            setsA: this.sets.A,
            setsB: this.sets.B,
            mode: this.mode,
            targetScore: this.targetScore,
            isFinished: false, // Or true if game over logic is triggered
            history: [] // TODO: Implement full history log
        };

        try {
            const response = await fetch('/api/save_match', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });
            const result = await response.json();
            if (result.status === 'success') {
                alert('Đã lưu kết quả trận đấu!');
                // Enable PDF Export
                const pdfBtn = document.getElementById('exportPdfBtn');
                pdfBtn.style.display = 'inline-flex';
                pdfBtn.href = `/export/pdf/${result.match_id}`;
            } else {
                alert('Lỗi khi lưu: ' + result.message);
            }
        } catch (error) {
            console.error('Error saving match:', error);
            alert('Lỗi kết nối server');
        }
    }
}

const game = new PickleballGame();
document.getElementById('saveMatchBtn').addEventListener('click', () => game.saveMatch());
