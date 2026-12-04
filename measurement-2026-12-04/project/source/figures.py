"""Vector figures from source records. Photos are registered image extracts, not illustrations."""
from collections import Counter
from graphics import Art, DATA, ROOT, BLUE, ORANGE, MUT, INK, GRID, LIGHT, WHITE, PALE, SAND
import json

detail=json.loads((ROOT/'source/data/pair_detail.json').read_text())
FRAMES=ROOT/'source/data/frames'
TITLES=['SO-101 task credit by stopping reason','Which rules separate the same 90 controller pairs?',
        'The last frame and the delivery sequence','When shorter attempts cost more joystick time per correct pickup']

def panel(a,x,y,letter,title):
    a.text(x,y,letter,11,'B',BLUE)
    a.text(x+17,y,title,10.7,'B',INK)

def diamond(a,x,y,r,c):
    a.poly([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c)

def fig1():
    a = Art(500, 151)
    panel(a, 0, 13, 'A', 'Same starting scene, different scores')
    panel(a, 225, 13, 'B', 'Scores by reason for stopping')
    a.line(213, 0, 213, 142, GRID, .65)
    a.text(0, 31, 'Pen into glass · both timed out', 8.7, 'A', MUT)

    # Same score scale for each member of the matched pair.
    score_left, score_width = 65, 128
    row_ys = (60, 102)
    for (model, score, seconds, _), y in zip(DATA['so']['example'], row_ys):
        mark_x = score_left + score_width * score / 100
        color = BLUE if score == 100 else ORANGE
        a.text(0, y, model, 9.7, 'B')
        a.text(0, y + 12, f'{seconds:.1f} s', 8.6, 'A', MUT)
        a.line(score_left, y, score_left + score_width, y, GRID, .9)
        a.line(score_left, y, mark_x, y, color, 2.1)
        a.circle(mark_x, y, 3.4, color)
        a.text(mark_x, y - 7, score, 10.5, 'B', color, 'center')
    for tick in (0, 50, 100):
        x = score_left + score_width * tick / 100
        a.line(x, 116, x, 119, MUT, .7)
        a.text(x, 129, tick, 8.3, 'A', MUT, 'center')
    a.line(score_left, 116, score_left + score_width, 116, MUT, .7)
    a.text((2 * score_left + score_width) / 2, 143, 'Task score (points)', 8.7, 'A', INK, 'center')

    gray = '#DFE4E6'
    categories = [('zero', gray), ('partial', ORANGE), ('full', BLUE)]
    for (key, color), x in zip(categories, (225, 296, 373)):
        a.rect(x, 24, 8, 8, color)
        a.text(x + 12, 31, {'zero': 'Zero (0)', 'partial': 'Partial (1–99)', 'full': 'Full (100)'}[key], 8.8)
    bar_left, bar_width = 225, 249
    for (label, key), y in zip([('Time limit', 'time limit'), ('Operator stop', 'operator')], row_ys):
        counts = detail['stops'][key]
        total = sum(counts.values())
        a.text(bar_left, y - 5, f'{label}  (n = {total})', 9.2, 'B')
        left = bar_left
        for category, color in categories:
            count = counts[category]
            width = bar_width * count / total
            a.rect(left, y, width, 15, color)
            if category == 'full':
                a.line(left + width, y + 7.5, 480, y + 7.5, BLUE, .7)
                a.text(483, y + 11, count, 10, 'B', BLUE)
            else:
                a.text(left + width / 2, y + 11, count, 10, 'B',
                       INK if category == 'zero' else WHITE, 'center')
            left += width
    a.line(bar_left, 122, bar_left + bar_width, 122, MUT, .7)
    for tick in (0, 25, 50, 75, 100):
        x = bar_left + tick * bar_width / 100
        a.line(x, 122, x, 125, MUT, .7)
        a.text(x, 133, f'{tick}%', 8.5, 'A', MUT, 'center')
    a.text(bar_left + bar_width / 2, 144, 'Share of attempts within each group',
           8.7, 'A', INK, 'center')
    return a

names={'bit into empty hole':'Insert bit into hole','kettle start':'Start kettle','kettle open':'Open kettle',
       'pen into glass':'Put pen in glass','write S with pen':'Write S with pen'}
matchups=[('groot/molmoact2','groot / molmoact2'),('groot/pi05','groot / pi05'),('molmoact2/pi05','molmoact2 / pi05')]

def fig2():
    a = Art(500, 258)
    data = detail['contrasts']
    by_task = {
        task: {key: Counter(marks) for key, marks in matchups_data.items()}
        for task, matchups_data in data.items()
    }
    totals = Counter()
    for matchup_counts in by_task.values():
        for counts in matchup_counts.values():
            totals.update(counts)
    n = sum(totals.values())
    prior = totals['full']
    added = totals['partial']
    still_tied = totals['tie']

    panel(a, 0, 12, 'A', 'How many pairs have unequal scores?')
    a.text(496, 12, 'Unequal scores', 9.0, 'B', INK, 'right')
    bar_left, bar_width = 110, 308
    gray = '#E1E6E7'
    rules = [
        ('Full credit only', '100 vs. below 100', prior, [(prior, BLUE, str(prior)),
                                    (n - prior, gray, f'{n - prior} tied')]),
        ('Three score bands', '0 / 1–99 / 100', prior + added, [(prior, BLUE, str(prior)),
                                              (added, ORANGE, f'{added} ties broken'),
                                              (still_tied, gray, f'{still_tied} tied')]),
    ]
    for y, (rule, scores, count, groups) in zip((22, 45), rules):
        a.text(0, y + 6.5, rule, 9.5, 'B')
        a.text(0, y + 16, scores, 8.0, 'A', MUT)
        left = bar_left
        for size, color, label in groups:
            width = bar_width * size / n
            a.rect(left, y, width, 15, color)
            a.text(left + width / 2, y + 10.9, label, 9.0, 'B',
                   INK if color == gray else WHITE, 'center')
            left += width
        a.text(496, y + 12, f'{count} / {n}', 12, 'B', INK, 'right')
    a.line(0, 68, 498, 68, GRID, .65)

    panel(a, 0, 83, 'B', f'Which tasks account for the {added} broken ties?')
    a.text(498, 83, '3 pairs per matchup in each task', 8.5, 'A', MUT, 'right')
    a.text(0, 101, 'Task', 8.9, 'B')
    first_col, col_step, col_width = 116, 73, 70
    for j, (_, label) in enumerate(matchups):
        a.text(first_col + j * col_step + col_width / 2, 101, label, 8.4, 'B', INK, 'center')
    rail_left, rail_width = 352, 113
    a.text(rail_left, 101, 'Task total (out of 9)', 8.9, 'B')

    task_gains = {task: sum(c['partial'] for c in groups.values())
                  for task, groups in by_task.items()}
    order = sorted(by_task, key=lambda task: (-task_gains[task], task))
    # Cell value is a count out of three. Totals on the right share a 0–9 scale.
    fills = ('#F1F3F3', '#F3DBC9', '#DAA17E', ORANGE)
    for i, task in enumerate(order):
        y = 111 + i * 13
        a.text(0, y + 3.1, names.get(task, task.capitalize()), 9.1)
        seen = 0
        for j, (key, _) in enumerate(matchups):
            counts = by_task[task][key]
            assert sum(counts.values()) == 3
            seen += sum(counts.values())
            gain = counts['partial']
            x = first_col + j * col_step
            a.rect(x, y - 5.6, col_width, 11.4, fills[gain])
            a.text(x + col_width / 2, y + 3.2, gain, 9.0, 'B' if gain else 'A',
                   WHITE if gain == 3 else INK, 'center')
        gain = task_gains[task]
        a.line(rail_left, y, rail_left + rail_width, y, GRID, .7)
        a.rect(rail_left, y - 2.6, rail_width * gain / seen, 5.2, ORANGE)
        a.text(488, y + 3.1, gain, 9.6, 'B', INK, 'right')
    a.line(0, 237, 498, 237, GRID, .8)
    a.text(0, 251, 'Across all tasks', 9.4, 'B')
    for j, (key, _) in enumerate(matchups):
        gain = sum(groups[key]['partial'] for groups in by_task.values())
        count = sum(sum(groups[key].values()) for groups in by_task.values())
        a.text(first_col + j * col_step + col_width / 2, 251,
               f'{gain} / {count}', 9.6, 'B', INK, 'center')
    a.text(488, 251, f'{added} / {n}', 10, 'B', ORANGE, 'right')
    return a


def fig3():
    a = Art(500, 385)
    panel(a, 0, 12, 'A', 'Two handovers ending with the roll on the table')
    for j, label in enumerate(('Before release', 'After release', 'Final frame')):
        a.text(146 + j * 141, 27, label, 9.0, 'B', MUT, 'center')
    # Tip coordinates locate the visible edge of the roll in each original crop.
    rows_of_frames = [
        (35, 0, 'Visible miss', ORANGE, [
            (736, 'At the gripper', .54, .53),
            (744, 'Falling free', .47, .69),
            (949, 'Ends at table edge', .14, .88)]),
        (135, 5, 'Confirmed', BLUE, [
            (875, 'Being lowered', .53, .63),
            (901, 'Gripper withdraws', .53, .64),
            (1202, 'Ends on table', .53, .62)]),
    ]
    for y, episode, outcome, color, frames in rows_of_frames:
        a.text(0, y+22, f'Episode {episode}', 9.1, 'B')
        a.text(0, y+37, outcome, 8.8, 'B', color)
        for j, (frame, label, fx, fy) in enumerate(frames):
            x = 79 + j*141
            w, h = 134, 75.4
            a.photograph(x, y, w, h, FRAMES/f'e{episode}-f{frame}.jpg')
            tx, ty = x+w*fx, y+h*fy
            for stroke, thickness in [(WHITE, 2.5), (color, 1.25)]:
                a.line(tx-12, ty-9, tx, ty, stroke, thickness)
                a.line(tx-4.5, ty-.9, tx, ty, stroke, thickness)
                a.line(tx-1.7, ty-4.2, tx, ty, stroke, thickness)
            a.text(x+w/2, y+h+10, f'{frame}  ·  {label}', 8.6, 'A', INK, 'center')
    b = Art(500, 157)
    panel(b, 0, 19, 'B', 'Delivery judgments from all ten recordings')
    episodes = DATA['tape']
    row_groups = [('Roll visible on table', 'Yes'), ('Location unclear', 'Unresolved')]
    outcomes = [
        ('Delivery confirmed', 'Observed delivery', BLUE),
        ('Visible miss', 'Visible miss', ORANGE),
        ('Unresolved', 'Unresolved', MUT),
    ]
    column_centers = (220, 327, 436)
    b.text(3, 49, 'What the final frame shows', 9.1, 'B')
    b.text(328, 36, 'Judgment from the full sequence', 9.4, 'B', INK, 'center')
    b.line(164, 40, 496, 40, GRID, .65)
    for (heading, _, color), x in zip(outcomes, column_centers):
        b.text(x, 52, heading, 9.4, 'B', color, 'center')
    b.line(0, 58, 498, 58, MUT, .75)
    # IDs next to each count let readers locate the two photographed episodes.
    for i, (label, end_view) in enumerate(row_groups):
        members = [row for row in episodes if row['end'] == end_view]
        top = 60 + i * 36
        if i == 0:
            b.rect(0, top, 498, 34, LIGHT)
        b.text(3, top + 13, label, 9.8, 'B')
        b.text(3, top + 26, f'{len(members)} episodes', 9.0, 'A', MUT)
        for (_, outcome, color), x in zip(outcomes, column_centers):
            ids = sorted(row['id'] for row in members if row['sequence'] == outcome)
            b.text(x, top + 14, len(ids), 12, 'B', color if ids else MUT, 'center')
            if ids:
                b.text(x, top + 27, 'Ep. ' + ', '.join(map(str, ids)), 8.6, 'A', MUT, 'center')

    b.line(0, 132, 498, 132, GRID, .75)
    b.text(3, 150, f'All {len(episodes)} episodes', 9.8, 'B')
    totals = Counter(row['sequence'] for row in episodes)
    for (_, outcome, color), x in zip(outcomes, column_centers):
        b.text(x, 150, totals[outcome], 11.4, 'B', color, 'center')
    a.line(0, 227, 500, 227, GRID, .65)
    a.add(b, 0, 227, 1, 'Sequence counts')
    return a

def fig4():
    a=Art(500,235);panel(a,0,12,'A','Assisted minus direct, in seconds');panel(a,283,12,'B','Five attempts per mode for p113')
    a.text(0,29,'Change in seconds per correct pickup',8.4,'A',MUT)
    x=lambda v:36+(v+31)*4.30
    y=lambda v:177-(v+130)*.60
    a.rect(x(-31),y(95),x(0)-x(-31),y(0)-y(95),SAND)
    for t in (-120,-60,0,60):
        a.line(x(-31),y(t),x(24),y(t),INK if t==0 else GRID,.95 if t==0 else .5)
        a.text(30,y(t)+3,t,8,'A',MUT,'right')
    for t in (-30,-20,-10,0,10,20):
        a.line(x(t),y(95),x(t),y(-130),INK if t==0 else GRID,.95 if t==0 else .5)
        a.text(x(t),190,t,7.8,'A',MUT,'center')
    a.rect(38,42,116,17,SAND)
    a.text(40,49,'Less time per attempt',7.8,'B',ORANGE)
    a.text(40,57,'More per correct pickup',7.8,'B',ORANGE)
    direction_counts=Counter()
    for p in DATA['harmonic']['people']:
        xa,ya=[p['assist'][i]-p['direct'][i] for i in (0,1)]
        direction_counts[(xa<0,ya<0)]+=1
        assert xa!=0 and ya!=0, 'Handle tied measurements before drawing the summary.'
        if xa*ya<0:
            diamond(a,x(xa),y(ya),4.1,ORANGE)
            if p['id']=='p100':
                a.line(x(xa)-2,y(ya)-5,x(xa)-10,y(ya)-13,ORANGE,.7)
                a.text(x(xa)-12,y(ya)-13,p['id'],8,'B',ORANGE,'right')
            else:a.text(x(xa)-1,y(ya)-7,p['id'],8,'B',ORANGE,'center')
        else:a.circle(x(xa),y(ya),3,BLUE,WHITE,.5)
    a.text(155,205,'Change in seconds per attempt',8.7,'A',MUT,'center')
    a.line(0,213,269,213,GRID,.6)
    for x_start,value,label,color in [
        (0,direction_counts[(True,True)],'lower on both',BLUE),
        (100,direction_counts[(False,False)],'higher on both',BLUE),
        (200,direction_counts[(True,False)]+direction_counts[(False,True)],'reversals',ORANGE),
    ]:
        a.text(x_start,228,value,12,'B',color)
        a.text(x_start+18,228,label,8.6,'A',INK)
    a.line(277,23,277,231,GRID,.65)
    person = next(row for row in DATA['harmonic']['people'] if row['id'] == 'p113')
    x_seconds = lambda sec: 293 + 2.78 * sec
    for x_key, mode, label, j in [(289, 'direct', 'Direct', 0), (397, 'assist', 'Assisted', 1)]:
        fill = WHITE if mode == 'direct' else BLUE
        a.circle(x_key, 36, 3.8, fill, BLUE, 1.35)
        a.text(x_key+9, 39, label, 9.2, 'B')
        a.text(x_key+9, 55, f"{person['correct'][j]}/{person['attempts'][j]} correct", 9, 'A')
    a.line(283, 65, 499, 65, GRID, .6)
    for k, (y_row, label) in enumerate([(107, 'Active seconds per attempt'),
                                         (163, 'Active seconds per correct pickup')]):
        a.text(286, y_row-14, label, 9.2, 'B')
        a.line(x_seconds(0), y_row, x_seconds(70), y_row, GRID, .6)
        positions = [person[mode][k] for mode in ('direct', 'assist')]
        a.line(x_seconds(positions[0]), y_row, x_seconds(positions[1]), y_row, BLUE, 1.4)
        for value, fill in zip(positions, (WHITE, BLUE)):
            x_value = x_seconds(value)
            a.circle(x_value, y_row, 4.0, fill, BLUE, 1.3)
            a.text(x_value, y_row+15, f'{value:.2f}', 9.4, 'B', INK, 'center')
    axis_y = 193
    a.line(x_seconds(0), axis_y, x_seconds(70), axis_y, MUT, .8)
    for tick in (0, 20, 40, 60):
        x_tick = x_seconds(tick)
        a.line(x_tick, axis_y, x_tick, axis_y+3, MUT, .8)
        a.text(x_tick, axis_y+13, tick, 8.4, 'A', MUT, 'center')
    a.text(286, 228, 'Seconds include time spent on misses.', 8.6, 'A', MUT)
    return a
