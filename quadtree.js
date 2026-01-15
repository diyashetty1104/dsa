class Point {
    constructor(x, y) { this.x = x; this.y = y; }
}

class Rect {
    constructor(x, y, w, h) {
        this.x = x; this.y = y; this.w = w; this.h = h;
    }
    contains(pt) {
        return (pt.x >= this.x - this.w && pt.x <= this.x + this.w &&
                pt.y >= this.y - this.h && pt.y <= this.y + this.h);
    }
    intersects(range) {
        return !(range.x - range.w > this.x + this.w || range.x + range.w < this.x - this.w ||
                 range.y - range.h > this.y + this.h || range.y + range.h < this.y - this.h);
    }
}

class QuadTree {
    constructor(boundary, n) {
        this.boundary = boundary;
        this.capacity = n;
        this.points = [];
        this.divided = false;
    }

    subdivide() {
        let {x, y, w, h} = this.boundary;
        this.nw = new QuadTree(new Rect(x - w/2, y - h/2, w/2, h/2), this.capacity);
        this.ne = new QuadTree(new Rect(x + w/2, y - h/2, w/2, h/2), this.capacity);
        this.sw = new QuadTree(new Rect(x - w/2, y + h/2, w/2, h/2), this.capacity);
        this.se = new QuadTree(new Rect(x + w/2, y + h/2, w/2, h/2), this.capacity);
        this.divided = true;
    }

    insert(pt) {
        if (!this.boundary.contains(pt)) return false;
        if (this.points.length < this.capacity) {
            this.points.push(pt);
            return true;
        }
        if (!this.divided) this.subdivide();
        return (this.nw.insert(pt) || this.ne.insert(pt) || this.sw.insert(pt) || this.se.insert(pt));
    }

    query(range, found) {
        if (!this.boundary.intersects(range)) return;
        for (let p of this.points) { if (range.contains(p)) found.push(p); }
        if (this.divided) {
            this.nw.query(range, found); this.ne.query(range, found);
            this.sw.query(range, found); this.se.query(range, found);
        }
    }

    show(ctx) {
        ctx.strokeStyle = "rgba(255,255,255,0.1)";
        ctx.strokeRect(this.boundary.x - this.boundary.w, this.boundary.y - this.boundary.h, this.boundary.w*2, this.boundary.h*2);
        if (this.divided) {
            this.nw.show(ctx); this.ne.show(ctx); this.sw.show(ctx); this.se.show(ctx);
        }
    }
}

// --- Animation Logic ---
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
canvas.width = 600; canvas.height = 600;

let points = [];
for (let i = 0; i < 400; i++) points.push({x: Math.random()*600, y: Math.random()*600, dx: Math.random()-0.5, dy: Math.random()-0.5});

let mouse = { x: 0, y: 0 };
canvas.onmousemove = (e) => { mouse.x = e.offsetX; mouse.y = e.offsetY; };

function draw() {
    ctx.fillStyle = "black"; ctx.fillRect(0,0,600,600);
    
    let boundary = new Rect(300, 300, 300, 300);
    let qt = new QuadTree(boundary, 4);

    points.forEach(p => {
        p.x += p.dx * 2; p.y += p.dy * 2;
        if(p.x < 0 || p.x > 600) p.dx *= -1;
        if(p.y < 0 || p.y > 600) p.dy *= -1;
        qt.insert(p);
        ctx.fillStyle = "white"; ctx.fillRect(p.x, p.y, 2, 2);
    });

    qt.show(ctx);

    let geofence = new Rect(mouse.x, mouse.y, 50, 50);
    ctx.strokeStyle = "#00ff88"; ctx.lineWidth = 2;
    ctx.strokeRect(geofence.x - 50, geofence.y - 50, 100, 100);

    let found = [];
    qt.query(geofence, found);
    found.forEach(p => { ctx.fillStyle = "#ff4444"; ctx.fillRect(p.x-2, p.y-2, 5, 5); });

    document.getElementById('count').innerText = points.length;
    document.getElementById('inZone').innerText = found.length;

    requestAnimationFrame(draw);
}
draw();