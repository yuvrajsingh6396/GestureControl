import math

def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def recognize(hand):
    index = hand[8].y < hand[6].y
    middle = hand[12].y < hand[10].y
    ring = hand[16].y < hand[14].y
    pinky = hand[20].y < hand[18].y

    thumb = hand[4].x < hand[3].x

    count = sum([index, middle, ring, pinky])
    pinch = distance(hand[4], hand[8]) < 0.05

    if pinch:
        return "PINCH"

    if count == 0:
        if hand[4].y < hand[3].y - 0.04:
            return "THUMBS UP"
        elif hand[4].y > hand[3].y + 0.04:
            return "THUMBS DOWN"
        return "FIST"

    if count == 4:
        if thumb:
            return "OPEN PALM"
        return "FOUR FINGERS"

    if index and middle and not ring and not pinky:
        return "PEACE"

    if index and middle and ring and not pinky:
        return "THREE FINGERS"

    if index and count == 1:
        return "INDEX"

    return "UNKNOWN"