"""The edit. 24 fps, 96 BPM -> 15 frames per beat, 60 per bar. Every cut is on a beat."""
B = 15
EDIT = [  # (id, frames, kind)  kind: r=rendered shot, c=card, k=black, x=flash (alternate take of a world)
 ('black0', 30, 'k'), ('S01', 120, 'r'), ('S02', 90, 'r'), ('C1', 75, 'c'), ('S03', 135, 'r'), ('S05', 60, 'r'), ('S06', 75, 'r'), ('C2', 75, 'c'),
 ('S07', 120, 'r'), ('S08', 105, 'r'), ('S09', 75, 'r'), ('C3', 60, 'c'), ('C4', 60, 'c'),
 ('S10', 75, 'r'), ('S11', 75, 'r'), ('S12', 60, 'r'), ('S13', 30, 'r'), ('S14', 60, 'r'), ('S15', 60, 'r'), ('C5', 30, 'c'), ('S16', 75, 'r'), ('S17', 45, 'r'), ('C6', 30, 'c'),
 ('S18', 75, 'r'), ('S19', 60, 'r'), ('C7', 30, 'c'), ('S21', 60, 'r'), ('S22', 75, 'r'),
 ('S23', 135, 'r'), ('S24', 105, 'r'), ('C8', 60, 'c'),
 ('S25', 60, 'r'), ('S26', 45, 'r'), ('S27', 45, 'r'), ('S28', 45, 'r'), ('S29', 30, 'r'), ('black1', 45, 'k'),
 ('S30', 75, 'r'), ('S31', 75, 'r'), ('S32', 105, 'r'), ('S33', 75, 'r'),
 ('S34', 15, 'r'), ('S35', 15, 'r'), ('S36', 30, 'r'), ('S37', 75, 'r'), ('F1', 15, 'r'), ('F2', 15, 'r'), ('F3', 15, 'r'), ('F4', 15, 'r'), ('S38', 60, 'r'), ('S39', 105, 'r'),
 ('black2', 30, 'k'), ('TITLE', 120, 'r'), ('C9', 60, 'c'), ('S40', 150, 'r'), ('END', 60, 'k')]
CARDS = {'C1': ['EVERY WINTER', 'THE FLOCK FLIES SOUTH'], 'C2': ['THIS YEAR', 'THEY LEFT WITHOUT ONE'], 'C3': ["HE CAN\u2019T FLY"], 'C4': ['BUT HE CAN PEDAL'],
 'C5': ['3,000 MILES'], 'C6': ['TWO WHEELS'], 'C7': ['ONE BELL'], 'C8': ['THE SKY ISN\u2019T THE ONLY', 'WAY HOME'], 'C9': ['COMING AS FAST AS HE CAN']}
def starts():
    t = 0; o = {}
    for i, n, k in EDIT: o[i] = (t, n, k); t += n
    return o, t
if __name__ == '__main__':
    o, t = starts()
    for k, (a, n, d) in o.items(): print(f'{k:7s} {a:5d} {n:4d} {a/24:7.2f}s bar {a/60:6.2f} {d}')
    print('total', t, t/24, 'rendered', sum(n for _, n, k in EDIT if k == 'r'))
