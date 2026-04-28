from node import Node

class CircularDoublyLinkedList:
    def __init__(self):
        self.head = None
        self.current = None

    def build(self, start, end):
        """Builds a circular doubly linked list with values from start to end (inclusive)."""
        for i in range(start, end + 1):
            new_node = Node(i)
            if self.head is None:
                self.head = new_node
                self.head.next = self.head
                self.head.prev = self.head
            else:
                tail = self.head.prev
                tail.next = new_node
                new_node.prev = tail
                new_node.next = self.head
                self.head.prev = new_node
        self.current = self.head

    def advance(self):
        """Moves the current pointer to the next node."""
        if self.current:
            self.current = self.current.next

    def go_back(self):
        """Moves the current pointer to the previous node."""
        if self.current:
            self.current = self.current.prev

    def find_and_set(self, value):
        """Finds a node by value and sets it as the current node."""
        if self.head is None:
            return False
            
        temp = self.head
        while True:
            if temp.data == value:
                self.current = temp
                return True
            temp = temp.next
            if temp == self.head:
                break
        return False

    def current_value(self):
        """Returns the data of the current node."""
        if self.current:
            return self.current.data
        return None
