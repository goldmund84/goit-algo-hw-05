class HashTable:
    """
    Клас HashTable: лінійне відкрите хешування з перестановкою
    елементів при видаленні. Значення ключів можуть бути будь-якими
    хешованими об'єктами Python.
    """

    def __init__(self, size: int = 11) -> None:
        self.size = size
        self.slots: list = [None] * self.size
        self.data: list = [None] * self.size

    def hashfunction(self, key) -> int:
        return hash(key) % self.size

    def rehash(self, old_hash: int) -> int:
        return (old_hash + 1) % self.size

    def put(self, key, value) -> None:
        slot = self.hashfunction(key)

        if self.slots[slot] is None:
            self.slots[slot] = key
            self.data[slot] = value
            return

        if self.slots[slot] == key:
            self.data[slot] = value
            return

        next_slot = self.rehash(slot)
        while (
            self.slots[next_slot] is not None
            and self.slots[next_slot] != key
        ):
            next_slot = self.rehash(next_slot)

        if self.slots[next_slot] is None:
            self.slots[next_slot] = key
            self.data[next_slot] = value
        else:
            self.data[next_slot] = value

    def get(self, key):
        start_slot = self.hashfunction(key)
        position = start_slot
        found = False
        stop = False
        data = None

        while self.slots[position] is not None and not found and not stop:
            if self.slots[position] == key:
                found = True
                data = self.data[position]
            else:
                position = self.rehash(position)
                if position == start_slot:
                    stop = True

        return data

    def delete(self, key):
        start_slot = self.hashfunction(key)
        position = start_slot
        found = False
        stop = False

        while self.slots[position] is not None and not found and not stop:
            if self.slots[position] == key:
                found = True
            else:
                position = self.rehash(position)
                if position == start_slot:
                    stop = True

        if not found:
            raise KeyError(f"Key {key!r} is not present in the HashTable")

        removed_value = self.data[position]
        self.slots[position] = None
        self.data[position] = None

        position = self.rehash(position)
        while self.slots[position] is not None:
            rehash_key = self.slots[position]
            rehash_value = self.data[position]
            self.slots[position] = None
            self.data[position] = None
            self.put(rehash_key, rehash_value)
            position = self.rehash(position)

        return removed_value

    def __setitem__(self, key, value) -> None:
        self.put(key, value)

    def __getitem__(self, key):
        data = self.get(key)
        if data is None:
            raise KeyError(key)
        return data

    def __delitem__(self, key) -> None:
        self.delete(key)


if __name__ == "__main__":
    table = HashTable()
    table[54] = "cat"
    table[26] = "dog"
    table[93] = "lion"
    table[17] = "tiger"
    table[77] = "bird"
    table[31] = "cow"
    table[44] = "goat"
    table[55] = "pig"
    table[20] = "chicken"

    print("Before delete:", table.get(26))
    table.delete(26)
    print("After delete:", table.get(26))
