import matplotlib.pyplot as plt
import matplotlib.patches as patches
import random

class Point:
    def __init__(self, x, y, driver_id):
        self.x = x
        self.y = y
        self.driver_id = driver_id

class Rect:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def contains(self, point):
        return (self.x - self.w <= point.x <= self.x + self.w and
                self.y - self.h <= point.y <= self.y + self.h)

    def intersects(self, other):
        return not (other.x - other.w > self.x + self.w or
                    other.x + other.w < self.x - self.w or
                    other.y - other.h > self.y + self.h or
                    other.y + other.h < self.y - self.h)

class QuadTree:
    def __init__(self, boundary, capacity):
        self.boundary = boundary
        self.capacity = capacity
        self.points = []
        self.divided = False

    def subdivide(self):
        x, y, w, h = self.boundary.x, self.boundary.y, self.boundary.w, self.boundary.h
        nw = Rect(x - w/2, y + h/2, w/2, h/2)
        self.northwest = QuadTree(nw, self.capacity)
        ne = Rect(x + w/2, y + h/2, w/2, h/2)
        self.northeast = QuadTree(ne, self.capacity)
        sw = Rect(x - w/2, y - h/2, w/2, h/2)
        self.southwest = QuadTree(sw, self.capacity)
        se = Rect(x + w/2, y - h/2, w/2, h/2)
        self.southeast = QuadTree(se, self.capacity)
        self.divided = True

    def insert(self, point):
        if not self.boundary.contains(point):
            return False
        if len(self.points) < self.capacity:
            self.points.append(point)
            return True
        if not self.divided:
            self.subdivide()
        return (self.northwest.insert(point) or self.northeast.insert(point) or 
                self.southwest.insert(point) or self.southeast.insert(point))

    def query(self, range_rect, found_points):
        if not self.boundary.intersects(range_rect):
            return
        for p in self.points:
            if range_rect.contains(p):
                found_points.append(p)
        if self.divided:
            self.northwest.query(range_rect, found_points)
            self.northeast.query(range_rect, found_points)
            self.southwest.query(range_rect, found_points)
            self.southeast.query(range_rect, found_points)

    def show(self, ax):
        x, y, w, h = self.boundary.x, self.boundary.y, self.boundary.w, self.boundary.h
        rect_patch = patches.Rectangle((x - w, y - h), w*2, h*2, fill=False, edgecolor='black', linewidth=0.5)
        ax.add_patch(rect_patch)
        if self.divided:
            self.northwest.show(ax)
            self.northeast.show(ax)
            self.southwest.show(ax)
            self.southeast.show(ax)

import matplotlib.animation as animation

# 1. Initialize data
DOMAIN = Rect(0, 0, 100, 100)
NUM_DRIVERS = 150
drivers = [Point(random.uniform(-100, 100), random.uniform(-100, 100), i) for i in range(NUM_DRIVERS)]

# Add velocities to drivers for movement
for p in drivers:
    p.dx = random.uniform(-1, 1)
    p.dy = random.uniform(-1, 1)

fig, ax = plt.subplots(figsize=(8, 8))

def animate(frame):
    ax.clear()
    
    # 2. Re-create the Quadtree from scratch for the new frame
    qt = QuadTree(DOMAIN, capacity=4)
    
    for p in drivers:
        # Move driver and bounce off walls
        p.x += p.dx
        p.y += p.dy
        if p.x > 100 or p.x < -100: p.dx *= -1
        if p.y > 100 or p.y < -100: p.dy *= -1
        
        qt.insert(p)

    # 3. Define the Geofence (it can move too!)
    geofence = Rect(0, 0, 40, 40)
    found_drivers = []
    qt.query(geofence, found_drivers)

    # 4. Drawing
    qt.show(ax) # Draw the shifting grid
    
    # Draw all drivers (Blue)
    all_x = [p.x for p in drivers]
    all_y = [p.y for p in drivers]
    ax.scatter(all_x, all_y, s=10, color='blue', alpha=0.5)

    # Draw found drivers (Red)
    found_x = [p.x for p in found_drivers]
    found_y = [p.y for p in found_drivers]
    ax.scatter(found_x, found_y, s=20, color='red')

    # Draw Geofence (Green)
    gf_patch = patches.Rectangle((geofence.x - geofence.w, geofence.y - geofence.h), 
                                 geofence.w*2, geofence.h*2, fill=False, edgecolor='green', linewidth=3)
    ax.add_patch(gf_patch)

    ax.set_xlim(-100, 100)
    ax.set_ylim(-100, 100)
    ax.set_title(f"Drivers in Zone: {len(found_drivers)} | Quadtree Depth dynamic")

# 5. Start the animation
ani = animation.FuncAnimation(fig, animate, frames=200, interval=50)
plt.show()