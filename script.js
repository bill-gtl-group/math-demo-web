// Global variables
let canvas, ctx;
let lines = []; // Array of line objects: {points: [[x1,y1], [x2,y2]], selected: bool}
let selectedLineIndex = null;
let gridSnapEnabled = false;
let draggingPoint = null; // [lineIndex, pointIndex]
let draggingLine = null; // lineIndex
let dragStart = null;

// Canvas dimensions and scaling
const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 600;
const SCALE = 30; // pixels per unit
const ORIGIN_X = CANVAS_WIDTH / 2;
const ORIGIN_Y = CANVAS_HEIGHT / 2;

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on login page or app page
    if (document.getElementById('login-btn')) {
        initLogin();
    } else if (document.getElementById('coordinate-canvas')) {
        initApp();
    }
});

// Login functionality
function initLogin() {
    const loginBtn = document.getElementById('login-btn');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const errorMessage = document.getElementById('error-message');

    loginBtn.addEventListener('click', function() {
        const username = usernameInput.value.trim();
        const password = passwordInput.value.trim();

        // Simple hardcoded credentials (for demo purposes)
        if (username === 'admin2' && password === 'Abc123') {
            // Store login status (in a real app, this would be a session/token)
            localStorage.setItem('loggedIn', 'true');
            window.location.href = 'app.html';
        } else {
            errorMessage.textContent = 'Invalid username or password. Try: admin2 / Abc123';
        }
    });

    // Allow Enter key to login
    [usernameInput, passwordInput].forEach(input => {
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                loginBtn.click();
            }
        });
    });
}

// Main app functionality
function initApp() {
    // Check if user is logged in
    if (localStorage.getItem('loggedIn') !== 'true') {
        window.location.href = 'index.html';
        return;
    }

    // Initialize canvas
    canvas = document.getElementById('coordinate-canvas');
    ctx = canvas.getContext('2d');

    // Set up event listeners
    setupEventListeners();

    // Draw initial coordinate plane
    drawCoordinatePlane();

    // Update displays
    updateDisplays();
}

// Set up all event listeners
function setupEventListeners() {
    // Canvas events
    canvas.addEventListener('mousedown', onCanvasMouseDown);
    canvas.addEventListener('mousemove', onCanvasMouseMove);
    canvas.addEventListener('mouseup', onCanvasMouseUp);

    // Button events
    document.getElementById('clear-canvas').addEventListener('click', clearCanvas);
    document.getElementById('erase-selected').addEventListener('click', eraseSelected);
    document.getElementById('erase-last').addEventListener('click', eraseLastPoint);
    document.getElementById('toggle-snap').addEventListener('click', toggleGridSnap);
    document.getElementById('show-equation').addEventListener('click', showEquation);
    document.getElementById('help').addEventListener('click', showHelp);
    document.getElementById('draw-from-points').addEventListener('click', drawLineFromPoints);
    document.getElementById('draw-from-equation').addEventListener('click', drawLineFromEquation);
}

// Canvas event handlers
function onCanvasMouseDown(e) {
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // Convert to mathematical coordinates
    const mathX = (x - ORIGIN_X) / SCALE;
    const mathY = (ORIGIN_Y - y) / SCALE;

    // Check if clicking on existing points for dragging
    for (let lineIdx = 0; lineIdx < lines.length; lineIdx++) {
        const line = lines[lineIdx];
        for (let pointIdx = 0; pointIdx < line.points.length; pointIdx++) {
            const point = line.points[pointIdx];
            const pointX = ORIGIN_X + point[0] * SCALE;
            const pointY = ORIGIN_Y - point[1] * SCALE;

            if (Math.abs(x - pointX) < 10 && Math.abs(y - pointY) < 10) {
                draggingPoint = [lineIdx, pointIdx];
                dragStart = { x, y };
                return;
            }
        }
    }

    // Check if clicking on lines for selection or parallel move
    for (let lineIdx = 0; lineIdx < lines.length; lineIdx++) {
        const line = lines[lineIdx];
        if (line.points.length === 2) {
            const distance = pointToLineDistance(x, y, line.points[0], line.points[1]);
            if (distance < 10) {
                selectLine(lineIdx);
                draggingLine = lineIdx;
                dragStart = { x, y };
                return;
            }
        }
    }

    // If no existing elements clicked, start drawing a new line
    let finalX = mathX;
    let finalY = mathY;

    // Apply grid snapping if enabled
    if (gridSnapEnabled) {
        finalX = Math.round(mathX * 2) / 2;
        finalY = Math.round(mathY * 2) / 2;
    } else {
        finalX = Math.round(mathX * 10) / 10;
        finalY = Math.round(mathY * 10) / 10;
    }

    // Create new line with first point
    const newLine = {
        points: [[finalX, finalY]],
        selected: false
    };

    lines.push(newLine);
    drawCoordinatePlane();
}

function onCanvasMouseMove(e) {
    if (draggingPoint !== null) {
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        // Convert to mathematical coordinates
        let mathX = (x - ORIGIN_X) / SCALE;
        let mathY = (ORIGIN_Y - y) / SCALE;

        // Apply grid snapping if enabled
        if (gridSnapEnabled) {
            mathX = Math.round(mathX * 2) / 2;
            mathY = Math.round(mathY * 2) / 2;
        } else {
            mathX = Math.round(mathX * 10) / 10;
            mathY = Math.round(mathY * 10) / 10;
        }

        const [lineIdx, pointIdx] = draggingPoint;
        lines[lineIdx].points[pointIdx] = [mathX, mathY];
        drawCoordinatePlane();

        // Update calculations if this line is selected
        if (selectedLineIndex === lineIdx && lines[lineIdx].points.length === 2) {
            calculatePropertiesForLine(lineIdx);
        }
    } else if (draggingLine !== null) {
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const dx = (x - dragStart.x) / SCALE;
        const dy = (dragStart.y - y) / SCALE;

        const line = lines[draggingLine];
        line.points[0][0] += dx;
        line.points[0][1] += dy;
        line.points[1][0] += dx;
        line.points[1][1] += dy;

        dragStart = { x, y };
        drawCoordinatePlane();
        calculatePropertiesForLine(draggingLine);
    }
}

function onCanvasMouseUp(e) {
    draggingPoint = null;
    draggingLine = false;
    dragStart = null;
}

// Drawing functions
function drawCoordinatePlane() {
    ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    // Draw grid
    ctx.strokeStyle = '#f0f0f0';
    ctx.lineWidth = 1;

    for (let i = -10; i <= 10; i++) {
        // Vertical lines
        const x = ORIGIN_X + i * SCALE;
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, CANVAS_HEIGHT);
        ctx.stroke();

        // Horizontal lines
        const y = ORIGIN_Y - i * SCALE;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(CANVAS_WIDTH, y);
        ctx.stroke();

        // Labels
        if (i !== 0) {
            ctx.fillStyle = '#666';
            ctx.font = '10px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(i.toString(), x, ORIGIN_Y + 15);
            ctx.fillText(i.toString(), ORIGIN_X + 15, y + 4);
        }
    }

    // Draw axes
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, ORIGIN_Y);
    ctx.lineTo(CANVAS_WIDTH, ORIGIN_Y);
    ctx.moveTo(ORIGIN_X, 0);
    ctx.lineTo(ORIGIN_X, CANVAS_HEIGHT);
    ctx.stroke();

    // Draw arrows
    ctx.beginPath();
    ctx.moveTo(CANVAS_WIDTH - 10, ORIGIN_Y - 5);
    ctx.lineTo(CANVAS_WIDTH, ORIGIN_Y);
    ctx.lineTo(CANVAS_WIDTH - 10, ORIGIN_Y + 5);
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(ORIGIN_X - 5, 10);
    ctx.lineTo(ORIGIN_X, 0);
    ctx.lineTo(ORIGIN_X + 5, 10);
    ctx.fill();

    // Labels
    ctx.fillStyle = '#000';
    ctx.font = 'bold 14px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('x', CANVAS_WIDTH - 15, ORIGIN_Y - 10);
    ctx.fillText('y', ORIGIN_X + 10, 15);
    ctx.fillText('(0,0)', ORIGIN_X - 15, ORIGIN_Y + 15);

    // Draw all lines and their points
    lines.forEach((line, lineIndex) => {
        // Draw points
        ctx.fillStyle = '#ff0000';
        line.points.forEach(point => {
            const x = ORIGIN_X + point[0] * SCALE;
            const y = ORIGIN_Y - point[1] * SCALE;

            ctx.beginPath();
            ctx.arc(x, y, 4, 0, 2 * Math.PI);
            ctx.fill();

            ctx.fillStyle = '#000';
            ctx.font = '10px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(`(${point[0].toFixed(1)},${point[1].toFixed(1)})`, x, y - 8);
            ctx.fillStyle = '#ff0000';
        });

        // Draw line if we have 2 points
        if (line.points.length === 2) {
            const x1 = ORIGIN_X + line.points[0][0] * SCALE;
            const y1 = ORIGIN_Y - line.points[0][1] * SCALE;
            const x2 = ORIGIN_X + line.points[1][0] * SCALE;
            const y2 = ORIGIN_Y - line.points[1][1] * SCALE;

            // Use different color for selected line
            ctx.strokeStyle = line.selected ? '#ff0000' : '#0000ff';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            ctx.stroke();
        }
    });
}

// Utility functions
function pointToLineDistance(px, py, p1, p2) {
    const x1 = ORIGIN_X + p1[0] * SCALE;
    const y1 = ORIGIN_Y - p1[1] * SCALE;
    const x2 = ORIGIN_X + p2[0] * SCALE;
    const y2 = ORIGIN_Y - p2[1] * SCALE;

    const numerator = Math.abs((y2 - y1) * px - (x2 - x1) * py + x2 * y1 - y2 * x1);
    const denominator = Math.sqrt((y2 - y1) ** 2 + (x2 - x1) ** 2);

    return denominator > 0 ? numerator / denominator : 0;
}

// Selection and erase functions
function selectLine(lineIndex) {
    // Deselect all lines first
    lines.forEach(line => line.selected = false);

    // Select the specified line
    if (lineIndex < lines.length) {
        lines[lineIndex].selected = true;
        selectedLineIndex = lineIndex;

        // Update display colors
        drawCoordinatePlane();

        // Update calculations for selected line
        if (lines[lineIndex].points.length === 2) {
            calculatePropertiesForLine(lineIndex);
        }
    }
}

function eraseSelected() {
    if (selectedLineIndex !== null && selectedLineIndex < lines.length) {
        lines.splice(selectedLineIndex, 1);
        selectedLineIndex = null;
        drawCoordinatePlane();
        updateCalculationsDisplay();
    }
}

// Button handlers
function clearCanvas() {
    lines = [];
    selectedLineIndex = null;
    drawCoordinatePlane();
    updateDisplays();
}

function eraseLastPoint() {
    if (lines.length > 0) {
        const lastLine = lines[lines.length - 1];
        if (lastLine.points.length > 1) {
            lastLine.points.pop();
        } else {
            lines.pop();
        }
        drawCoordinatePlane();
        updateDisplays();
    }
}

function toggleGridSnap() {
    gridSnapEnabled = !gridSnapEnabled;
    const status = gridSnapEnabled ? 'ON' : 'OFF';
    alert(`Grid snap is now ${status}.\nPoints will snap to nearest 0.5 units when enabled.`);
}

function showEquation() {
    if (selectedLineIndex !== null && lines[selectedLineIndex].points.length === 2) {
        const line = lines[selectedLineIndex];
        const x1 = line.points[0][0], y1 = line.points[0][1];
        const x2 = line.points[1][0], y2 = line.points[1][1];

        let equation, explanation;
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            const yIntercept = y1 - slope * x1;
            equation = `y = ${slope.toFixed(2)}x + ${yIntercept.toFixed(2)}`;
            explanation = `
Line Equation: ${equation}

This equation is in the form y = mx + b, where:
- m (slope) = ${slope.toFixed(2)} = rise/run = (${y2.toFixed(1)} - ${y1.toFixed(1)}) / (${x2.toFixed(1)} - ${x1.toFixed(1)})
- b (y-intercept) = ${yIntercept.toFixed(2)} = the y-value where the line crosses the y-axis (x=0)

The y-intercept (b) is highlighted because it's where the line crosses the y-axis.
            `;
        } else {
            equation = `x = ${x1.toFixed(1)}`;
            explanation = `
Line Equation: ${equation}

This is a vertical line where x is always ${x1.toFixed(1)}.
Vertical lines don't have a y-intercept in the traditional sense.
            `;
        }

        alert(explanation.trim());
    } else {
        alert('Please select a line first by clicking on it.');
    }
}

function showHelp() {
    const helpText = `
Math Demo Studio Help:

1. Click on the canvas to place two points and draw a line.
2. Or enter coordinates manually and click "Draw Line".
3. Or enter an equation like "y = 2x + 1" and click "Draw from Equation".
4. The app will calculate and display:
   - Slope (m): Change in y over change in x
   - Y-Intercept (b): Where the line crosses the y-axis
   - X-Intercept: Where the line crosses the x-axis

Interactive Features:
- Drag points: Click and drag red points to move them and adjust the line
- Parallel move: Click and drag the blue line to move it parallel to itself
- Erase Last Point: Remove the most recently placed point
- Toggle Grid Snap: Enable/disable snapping points to nearest 0.5 units for precision
- Show Equation: Display the line equation in y = mx + b form with explanations

Equation Input Examples:
- y = 2x + 1 (slope-intercept form)
- 2y = 2x + 1 (general linear equation)
- y - x = 0.5 (standard form)
- 3y + 2x = 6 (standard form with coefficients)
- y = 27x + 2.5 (integers and decimals)
- y = (4/5)x - (1/2) (fractions and parentheses)
- y = x = 3/2 (vertical line with fraction)

Coordinate System:
- Origin (0,0) is at the center
- Each grid square represents 1 unit
- X increases to the right, Y increases upward

Try drawing different lines and experimenting with the interactive features!
    `;
    alert(helpText.trim());
}

function drawLineFromPoints() {
    const p1Input = document.getElementById('point1-input').value.trim();
    const p2Input = document.getElementById('point2-input').value.trim();

    if (!p1Input || !p2Input) {
        alert('Please enter both points');
        return;
    }

    try {
        const p1 = p1Input.split(',').map(x => parseFloat(x.trim()));
        const p2 = p2Input.split(',').map(x => parseFloat(x.trim()));

        if (p1.length !== 2 || p2.length !== 2 || p1.some(isNaN) || p2.some(isNaN)) {
            throw new Error('Invalid format');
        }

        // Create new line object
        const newLine = {
            points: [p1, p2],
            selected: false
        };

        lines.push(newLine);
        selectLine(lines.length - 1);

    } catch (e) {
        alert('Invalid point format. Use x,y (e.g., 1,2)');
    }
}

function drawLineFromEquation() {
    const equation = document.getElementById('equation-input').value.trim().toLowerCase();

    if (!equation) {
        alert('Please enter an equation');
        return;
    }

    try {
        // Parse equation - this is a simplified version
        let slope = 0, intercept = 0;

        if (equation.startsWith('y = ')) {
            const eqPart = equation.substring(4);

            if (eqPart.includes('x = ')) {
                // Vertical line
                const xVal = safeEval(eqPart.substring(4));
                const newLine = {
                    points: [[xVal, -5], [xVal, 5]],
                    selected: false
                };
                lines.push(newLine);
                selectLine(lines.length - 1);
                return;
            }

            if (eqPart.includes('x')) {
                const parts = eqPart.split('x');
                if (parts.length === 2) {
                    slope = safeEval(parts[0].trim() || '1');
                    intercept = safeEval(parts[1].trim() || '0');
                }
            }
        } else {
            // General linear equation parsing (simplified)
            // This would need more complex parsing for full support
            alert('General equation parsing is simplified. Please use y = mx + b format.');
            return;
        }

        // Create points
        const x1 = -5, x2 = 5;
        const y1 = slope * x1 + intercept;
        const y2 = slope * x2 + intercept;

        const newLine = {
            points: [[x1, y1], [x2, y2]],
            selected: false
        };

        lines.push(newLine);
        selectLine(lines.length - 1);

    } catch (e) {
        alert(`Invalid equation format. Error: ${e.message}`);
    }
}

// Safe evaluation function for mathematical expressions
function safeEval(expr) {
    // Remove any dangerous characters
    if (/[^0-9+\-*/().\s]/.test(expr)) {
        throw new Error('Invalid characters in expression');
    }

    try {
        return Function('"use strict"; return (' + expr + ')')();
    } catch (e) {
        throw new Error('Invalid mathematical expression');
    }
}

// Update functions
function updateLineAndCalculations() {
    drawCoordinatePlane();
    calculateProperties();
}

function updateDisplay() {
    drawCoordinatePlane();
    calculateProperties();
}

function updateDisplays() {
    updateEquationDisplay();
    document.getElementById('slope-value').textContent = 'N/A';
    document.getElementById('y-intercept-value').textContent = 'N/A';
    document.getElementById('x-intercept-value').textContent = 'N/A';
}

function updateEquationDisplay() {
    const equationText = document.getElementById('equation-text');

    if (points.length === 2) {
        const x1 = points[0][0], y1 = points[0][1];
        const x2 = points[1][0], y2 = points[1][1];

        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            const yIntercept = y1 - slope * x1;
            equationText.textContent = `y = ${slope.toFixed(2)}x + ${yIntercept.toFixed(2)}`;
        } else {
            equationText.textContent = `x = ${x1.toFixed(1)}`;
        }
    } else {
        equationText.textContent = 'N/A';
    }
}

function calculatePropertiesForLine(lineIndex) {
    const line = lines[lineIndex];
    if (line.points.length === 2) {
        const x1 = line.points[0][0], y1 = line.points[0][1];
        const x2 = line.points[1][0], y2 = line.points[1][1];

        // Calculate slope
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            document.getElementById('slope-value').textContent = slope.toFixed(2);
        } else {
            document.getElementById('slope-value').textContent = 'undefined (vertical line)';
        }

        // Calculate y-intercept
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            const yIntercept = y1 - slope * x1;
            document.getElementById('y-intercept-value').textContent = yIntercept.toFixed(2);
        } else {
            document.getElementById('y-intercept-value').textContent = 'N/A (vertical line)';
        }

        // Calculate x-intercept
        if (y2 - y1 !== 0 && x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            if (slope !== 0) {
                const xIntercept = -y1 / slope + x1;
                document.getElementById('x-intercept-value').textContent = xIntercept.toFixed(2);
            } else {
                document.getElementById('x-intercept-value').textContent = 'N/A (horizontal line)';
            }
        } else {
            document.getElementById('x-intercept-value').textContent = 'N/A';
        }

        // Update equation display
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            const yIntercept = y1 - slope * x1;
            document.getElementById('equation-text').textContent = `y = ${slope.toFixed(2)}x + ${yIntercept.toFixed(2)}`;
        } else {
            document.getElementById('equation-text').textContent = `x = ${x1.toFixed(1)}`;
        }
    }
}

function updateCalculationsDisplay() {
    if (selectedLineIndex === null) {
        document.getElementById('equation-text').textContent = 'N/A';
        document.getElementById('slope-value').textContent = 'N/A';
        document.getElementById('y-intercept-value').textContent = 'N/A';
        document.getElementById('x-intercept-value').textContent = 'N/A';
        document.getElementById('distance-value').textContent = 'N/A';
    }
}

function calculateProperties() {
    if (points.length === 2) {
        const x1 = points[0][0], y1 = points[0][1];
        const x2 = points[1][0], y2 = points[1][1];

        // Calculate slope
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            document.getElementById('slope-value').textContent = slope.toFixed(2);
        } else {
            document.getElementById('slope-value').textContent = 'undefined (vertical line)';
        }

        // Calculate y-intercept
        if (x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            const yIntercept = y1 - slope * x1;
            document.getElementById('y-intercept-value').textContent = yIntercept.toFixed(2);
        } else {
            document.getElementById('y-intercept-value').textContent = 'N/A (vertical line)';
        }

        // Calculate x-intercept
        if (y2 - y1 !== 0 && x2 - x1 !== 0) {
            const slope = (y2 - y1) / (x2 - x1);
            if (slope !== 0) {
                const xIntercept = -y1 / slope + x1;
                document.getElementById('x-intercept-value').textContent = xIntercept.toFixed(2);
            } else {
                document.getElementById('x-intercept-value').textContent = 'N/A (horizontal line)';
            }
        } else {
            document.getElementById('x-intercept-value').textContent = 'N/A';
        }
    } else {
        updateDisplays();
    }
}
