#!/usr/bin/env python3
import rospy
import math
from geometry_msgs.msg import Twist
from turtlesim.srv import TeleportAbsolute, SetPen, Spawn, Kill
import threading

pubs = {}

def kill_turtle(name):
    try:
        rospy.wait_for_service('/kill', timeout=2.0)
        killer = rospy.ServiceProxy('/kill', Kill)
        killer(name)
        rospy.loginfo(f"Killed {name}")
    except:
        pass

def spawn_turtle(name, x, y, theta):
    rospy.wait_for_service('/spawn')
    spawner = rospy.ServiceProxy('/spawn', Spawn)
    spawner(x, y, theta, name)
    rospy.loginfo(f"Spawned {name}")

def teleport(name, x, y, theta=0.0):
    rospy.wait_for_service(f'/{name}/teleport_absolute')
    tp = rospy.ServiceProxy(f'/{name}/teleport_absolute', TeleportAbsolute)
    tp(x, y, theta)

def pen_up(name):
    rospy.wait_for_service(f'/{name}/set_pen')
    sp = rospy.ServiceProxy(f'/{name}/set_pen', SetPen)
    sp(0, 0, 0, 8, 1)

def pen_down(name, r=221, g=143, b=173, width=8):
    rospy.wait_for_service(f'/{name}/set_pen')
    sp = rospy.ServiceProxy(f'/{name}/set_pen', SetPen)
    sp(r, g, b, width, 0)

def draw_line(name, x1, y1, x2, y2):
    pen_up(name)
    teleport(name, x1, y1)
    pen_down(name)
    steps = 20
    for i in range(steps+1):
        t = i / steps
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)
        teleport(name, x, y)
        rospy.sleep(0.02)

def draw_arc(name, cx, cy, radius, start_angle, end_angle):
    steps = 16
    pen_up(name)
    for i in range(steps+1):
        t = i / steps
        angle = start_angle + t * (end_angle - start_angle)
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        if i == 0:
            teleport(name, x, y)
            pen_down(name)
        else:
            teleport(name, x, y)
        rospy.sleep(0.03)

def jump_to(name, x, y, theta=0.0):
    pen_up(name)
    teleport(name, x, y, theta)
    rospy.sleep(0.1)
    pen_down(name)

def drive_to(name, x2, y2):
    from turtlesim.msg import Pose
    try:
        pose = rospy.wait_for_message(f'/{name}/pose', Pose, timeout=1.0)
        x1, y1 = pose.x, pose.y
    except:
        return
    steps = 20
    for i in range(1, steps+1):
        t = i / steps
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)
        teleport(name, x, y)
        rospy.sleep(0.02)


def draw_zero(name, ox, oy):
    rospy.loginfo(f"[{name}] Drawing 0...")
    w   = 1.6
    h   = 3.0
    rad = 0.35

    draw_line(name, ox+rad,    oy,       ox+w-rad,  oy      )
    draw_arc (name, ox+w-rad,  oy+rad,   rad, -math.pi/2,       0         )
    draw_line(name, ox+w,      oy+rad,   ox+w,      oy+h-rad               )
    draw_arc (name, ox+w-rad,  oy+h-rad, rad,  0,               math.pi/2 )
    draw_line(name, ox+w-rad,  oy+h,     ox+rad,    oy+h                   )
    draw_arc (name, ox+rad,    oy+h-rad, rad,  math.pi/2,       math.pi   )
    draw_line(name, ox,        oy+h-rad, ox,        oy+rad                 )
    draw_arc (name, ox+rad,    oy+rad,   rad,  math.pi,  3*math.pi/2      )

def draw_one(name, ox, oy):
    rospy.loginfo(f"[{name}] Drawing 1...")
    w = 1.6
    h = 3.0

    jump_to(name, ox+0.2,    oy+h-0.4)

    pen_down(name)
    drive_to(name, ox+w*0.4, oy+h    )   # serif up
    drive_to(name, ox+w*0.4, oy      )   # straight down
    drive_to(name, ox+0.1,   oy      )   # base left
    jump_to (name, ox+w*0.4, oy      )   # reposition center base
    pen_down(name)
    drive_to(name, ox+w-0.1, oy      )   # base right


def draw_four(name, ox, oy):
    rospy.loginfo(f"[{name}] Drawing 4...")
    w   = 1.6
    h   = 3.0
    mid = oy + h * 0.55
    rad = 0.35

    draw_line(name, ox,      oy+h,    ox,      mid+rad  )
    draw_arc (name, ox+rad,  mid+rad, rad, math.pi, 3*math.pi/2)
    draw_line(name, ox+rad,  mid,     ox+w,    mid      )
    draw_line(name, ox+w,    oy+h,    ox+w,    oy       )


def draw_six(name, ox, oy):
    rospy.loginfo(f"[{name}] Drawing 6...")
    w   = 1.6
    h   = 3.0
    mid = oy + h * 0.5
    rad = 0.35

    draw_line(name, ox+w-rad, oy+h,   ox+rad,   oy+h        )
    draw_arc (name, ox+rad,   oy+h-rad, rad, math.pi/2, math.pi     )
    draw_line(name, ox,       oy+h-rad, ox,      oy+rad      )
    draw_arc (name, ox+rad,   oy+rad,  rad, math.pi,   3*math.pi/2  )
    draw_line(name, ox+rad,   oy,      ox+w-rad, oy           )
    draw_arc (name, ox+w-rad, oy+rad,  rad, -math.pi/2, 0    )
    draw_line(name, ox+w,     oy+rad,  ox+w,     mid-rad      )
    draw_arc (name, ox+w-rad, mid-rad, rad, 0,   math.pi/2    )
    draw_line(name, ox+w-rad, mid,     ox,       mid           )


def main():
    rospy.init_node('hw1_U2210146')
    rospy.sleep(1.5)

    kill_turtle('turtle1')
    rospy.sleep(0.5)

    pos = {
        'turtle1': (2.0, 5.0),
        'turtle2': (4.2, 5.0),
        'turtle3': (5.8, 5.0),
        'turtle4': (8.0, 5.0),
    }

    for name, (x, y) in pos.items():
        spawn_turtle(name, x, y, 0.0)
    rospy.sleep(1.0)

    for name in pos:
        pubs[name] = rospy.Publisher(f'/{name}/cmd_vel', Twist, queue_size=10)
    rospy.sleep(0.5)

    for name in pos:
        pen_up(name)

    t1 = threading.Thread(target=draw_zero, args=('turtle1', pos['turtle1'][0], pos['turtle1'][1]))
    t2 = threading.Thread(target=draw_one,  args=('turtle2', pos['turtle2'][0], pos['turtle2'][1]))
    t3 = threading.Thread(target=draw_four, args=('turtle3', pos['turtle3'][0], pos['turtle3'][1]))
    t4 = threading.Thread(target=draw_six,  args=('turtle4', pos['turtle4'][0], pos['turtle4'][1]))

    t1.start(); t2.start(); t3.start(); t4.start()
    t1.join();  t2.join();  t3.join();  t4.join()

    rospy.loginfo("Drawing complete! Removing turtles...")
    rospy.sleep(1.0)


    kill_turtle('turtle1')
    kill_turtle('turtle2')
    kill_turtle('turtle3')
    kill_turtle('turtle4')

    rospy.loginfo("Done! 0146 drawn, turtles removed ")

if __name__ == '__main__':
    main()