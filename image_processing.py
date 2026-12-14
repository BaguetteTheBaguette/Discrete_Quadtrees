import random
import tkinter as tk

class Point:
    """A point in 2D space. repr is to view the point in a readable format."""
    def __init__(self, x, y): # x and y are coordinates
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"


class Rectangle:
    """A rectangle in 2D space. contains returns true if a point is inside the rectangle and intersects returns true if two rectangles overlap."""
    def __init__(self, x, y, w, h):
        self.x = x # (x, y) is the center; w and h are half-widths/half-heights
        self.y = y
        self.w = w
        self.h = h

    def contains(self, point):
        # point is inside the rectangle if its x and y coordinates are within the bounds of the rectangle
        # checks if point.x is between left and right edge; checks if point.y is between top and bottom
        return (self.x - self.w <= point.x <= self.x + self.w and
                self.y - self.h <= point.y <= self.y + self.h)

    def intersects(self, range_rect):
        # range_rect is another rectangle; returns true if the two rectangles overlap
        return not (range_rect.x - range_rect.w > self.x + self.w or
                    range_rect.x + range_rect.w < self.x - self.w or
                    range_rect.y - range_rect.h > self.y + self.h or
                    range_rect.y + range_rect.h < self.y - self.h)


class Quadtree:
    """Builds a quadtree to store points. quadtree subdivides when the number of points exceeds the capacity."""
    def __init__(self, boundary, capacity=4): # boundary is a rectangle, capacity is the max number of points per node
        self.boundary = boundary
        self.capacity = capacity
        self.points = []
        self.divided = False

    def subdivide(self):
        # x + w, y - h is the center of the northeast quadrant; 
        # x - w, y - h is the center of the northwest quadrant; 
        # x + w, y + h is the center of the southeast quadrant; 
        # x - w, y + h is the center of the southwest quadrant
        x, y = self.boundary.x, self.boundary.y
        w, h = self.boundary.w / 2, self.boundary.h / 2 # half of half-size(centerof children)

        self.northeast = Quadtree(Rectangle(x + w, y - h, w, h), self.capacity)
        self.northwest = Quadtree(Rectangle(x - w, y - h, w, h), self.capacity)
        self.southeast = Quadtree(Rectangle(x + w, y + h, w, h), self.capacity)
        self.southwest = Quadtree(Rectangle(x - w, y + h, w, h), self.capacity)
        self.divided = True # mark node as divided

    def insert(self, point):
        # check if the point is within the boundary of this quadtree node
        if not self.boundary.contains(point):
            return False

        if len(self.points) < self.capacity:
            # if the current node has space, add the point to this node
            self.points.append(point)
            return True

        if not self.divided:
            # if the node is not divided yet and is at capacity, subdivide it into four quadrants
            self.subdivide()

        # try to insert the point into one of the four children quadrants
        return (self.northeast.insert(point) or
                self.northwest.insert(point) or
                self.southeast.insert(point) or
                self.southwest.insert(point))

    def query(self, range_rect, found=None):
        # found is a list of points that are within the range_rect; if found is None, initialize it as an empty list
        if found is None:
            found = []

        # check if the range rectangle intersects with the boundary of this quadtree node
        if not self.boundary.intersects(range_rect):
            return found

        # if the range rectangle intersects, check each point in this node to see if it is contained within the range rectangle; if so, add it to the found list
        for p in self.points:
            if range_rect.contains(p):
                found.append(p)

        # if the node is divided(has children), recursively search each of the four quadrants
        if self.divided:
            self.northwest.query(range_rect, found)
            self.northeast.query(range_rect, found)
            self.southwest.query(range_rect, found)
            self.southeast.query(range_rect, found)

        return found

    def draw(self, canvas, root_boundary, canvas_size, margin=20,
             query_range=None, found=None):
        # draw the quadtree on the canvas
        found = found or []
        plot_size = canvas_size - 2 * margin

        def to_canvas(point):
            # convert a point in the quadtree's coordinate system to canvas coordinates; 
            # scale and translate the point based on the root boundary and canvas size
            x = margin + ((point.x - root_boundary.x + root_boundary.w)
                          / (2 * root_boundary.w) * plot_size)
            y = margin + ((point.y - root_boundary.y + root_boundary.h)
                          / (2 * root_boundary.h) * plot_size)
            return x, y

        def draw_rectangle(rectangle, outline):
            # draw a rectangle on the canvas;
            # convert the rectangle's coordinates to canvas coordinates and use create_rectangle to draw it
            left, top = to_canvas(Point(rectangle.x - rectangle.w,
                                        rectangle.y - rectangle.h))
            right, bottom = to_canvas(Point(rectangle.x + rectangle.w,
                                            rectangle.y + rectangle.h))
            canvas.create_rectangle(left, top, right, bottom,
                                    outline=outline, width=1)

        def draw_node(node):
            # draw the boundary of the quadtree node and its points; 
            # if the node is divided, recursively draw its quadrants
            draw_rectangle(node.boundary, "gray")

            for point in node.points:
                x, y = to_canvas(point)
                color = "blue" if point in found else "black"
                canvas.create_oval(x - 4, y - 4, x + 4, y + 4,
                                   fill=color, outline=color)

            if node.divided:
                draw_node(node.northwest)
                draw_node(node.northeast)
                draw_node(node.southwest)
                draw_node(node.southeast)

        draw_node(self)

        if query_range is not None:
            # draw the query range rectangle on the canvas in blue with a thicker outline
            left, top = to_canvas(Point(query_range.x - query_range.w,
                                        query_range.y - query_range.h))
            right, bottom = to_canvas(Point(query_range.x + query_range.w,
                                            query_range.y + query_range.h))
            canvas.create_rectangle(left, top, right, bottom,
                                    outline="blue", width=3)


def visualize(capacity=4, point_count=20, seed=7,
              query_range=None, canvas_size=700):
    # visualize the quadtree with a given capacity, number of points, random seed, query range, and canvas size
    root_boundary = Rectangle(0, 0, 100, 100)
    tree = Quadtree(root_boundary, capacity)

    random.seed(seed)

    # insert random points into the quadtree
    for _ in range(point_count):
        tree.insert(Point(random.uniform(-100, 100),
                          random.uniform(-100, 100)))

    # if no query range is provided, use a default rectangle for querying
    if query_range is None:
        query_range = Rectangle(25, 25, 40, 40)

    found = tree.query(query_range)

    window = tk.Tk()
    window.title("Discrete Quadtree Visualization")

    canvas = tk.Canvas(window, width=canvas_size, height=canvas_size,
                       bg="white")
    canvas.pack()
    tree.draw(canvas, root_boundary, canvas_size,
              query_range=query_range, found=found)

    canvas.create_text(canvas_size - 20, 15, anchor="ne",
                       text=f"Found in range: {len(found)}",
                       fill="blue")

    window.mainloop()


if __name__ == "__main__":
    visualize(
        capacity=4,
        point_count=75,
        seed=7,
        query_range=Rectangle(0, 0, 40, 40),
    )
