"""Завдання 1. Оптимізація доступу до даних за допомогою LRU-кешу."""

import random
import time

N = 100_000
Q = 50_000
CACHE_CAPACITY = 1000


# ---------- LRU-кеш (хеш-таблиця + двобічно зв'язаний список) ----------

class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        node = Node(key, value)
        node.next = self.head
        if self.head:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node
        return node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node is not self.head:
            self.remove(node)
            node.next = self.head
            self.head.prev = node
            self.head = node

    def remove_last(self):
        last = self.tail
        if last:
            self.remove(last)
        return last


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.value
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.key]
            self.cache[key] = self.list.push(key, value)


# Сигнатури функцій задані умовою і не містять кешу, тому він глобальний
cache = LRUCache(CACHE_CAPACITY)


# ---------- Функції без кешу ----------

def range_sum_no_cache(array, left, right):
    """Повертає суму array[left : right + 1] без кешування."""
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    """Оновлює елемент масиву без кешування."""
    array[index] = value


# ---------- Функції з кешем ----------

def range_sum_with_cache(array, left, right):
    """Повертає суму з кешу, а в разі cache-miss обчислює її та зберігає."""
    key = (left, right)
    result = cache.get(key)
    # Елементи строго додатні, тому сума ніколи не дорівнює -1
    if result == -1:
        result = sum(array[left:right + 1])
        cache.put(key, result)
    return result


def update_with_cache(array, index, value):
    """Оновлює масив і видаляє з кешу всі діапазони, що містять index."""
    array[index] = value
    # Спочатку збираємо ключі: словник не можна змінювати під час обходу
    stale_keys = [key for key in cache.cache if key[0] <= index <= key[1]]
    for key in stale_keys:
        cache.list.remove(cache.cache.pop(key))


# ---------- Тестування ----------

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


def run_queries(array, queries, range_sum, update):
    """Виконує всі запити, повертає (час у секундах, список сум)."""
    results = []
    start = time.perf_counter()
    for kind, a, b in queries:
        if kind == "Range":
            results.append(range_sum(array, a, b))
        else:
            update(array, a, b)
    return time.perf_counter() - start, results


def main():
    array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    # Кожен прогін отримує власну копію масиву, бо Update його змінює
    time_no_cache, results_no_cache = run_queries(
        array.copy(), queries, range_sum_no_cache, update_no_cache)
    time_cache, results_cache = run_queries(
        array.copy(), queries, range_sum_with_cache, update_with_cache)

    if results_no_cache != results_cache:
        raise RuntimeError("Результати з кешем і без кешу не збігаються")

    speedup = time_no_cache / time_cache
    print(f"Без кешу : {time_no_cache:6.2f} c")
    print(f"LRU-кеш  : {time_cache:6.2f} c  (прискорення ×{speedup:.1f})")


if __name__ == "__main__":
    main()
