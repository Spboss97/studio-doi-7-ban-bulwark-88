"""Puts pictures, sound and words of one opening film together: python ghep.py FILM FRAMES-FOLDER OUT.mp4 [step=1] [mau=1 (a rough cut: quicker, smaller)]
FRAMES-FOLDER holds pFILM-NNNNN.png from dung.py. Pictures that are missing are shown longer, so a rough cut may have only every n-th. Needs ffmpeg with libass, numpy, scipy."""
import sys, os, glob, subprocess, tempfile
film, folder, out = sys.argv[1:4]; A = dict(q.split('=') for q in sys.argv[4:]); here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp()
got = sorted(glob.glob(os.path.join(glob.escape(folder), 'p%s-*.png' % film))); no = [int(os.path.basename(f)[3:8]) for f in got]; assert got, 'no pictures'
sys.path.insert(0, here); DUR = {'1': [7.0, 4.2, 6.0, 5.2, 3.8, 5.4, 4.4], '2': [3.4, 3.6, 7.6, 4.6, 3.0, 5.6, 4.2, 7.2, 3.8], '3': [9.5, 6.0, 5.0, 6.5]}[film]; end = round(sum(DUR) * 24)
with open(tmp + '/l.txt', 'w') as f:
    for i, (g, k) in enumerate(zip(got, no)): f.write("file '%s'\nduration %.5f\n" % (os.path.abspath(g), ((no[i + 1] if i + 1 < len(no) else end) - k) / 24))
    f.write("file '%s'\n" % os.path.abspath(got[-1]))
subprocess.run([sys.executable, here + '/tieng.py', film, tmp + '/t.wav', tmp + '/p.ass'], check=True)
W, H = (1280, 720) if A.get('mau') else (1920, 1080); h = round(W * 804 / 1920 / 2) * 2
vf = 'fps=24,scale=%d:%d:flags=lanczos,pad=%d:%d:0:%d:black,ass=%s/p.ass,tpad=stop_mode=add:stop_duration=1.5:color=black' % (W, h, W, H, (H - h) // 2, tmp)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', tmp + '/l.txt', '-i', tmp + '/t.wav', '-vf', vf, '-c:v', 'libx264', '-preset', 'fast' if A.get('mau') else 'slow', '-crf', '21' if A.get('mau') else '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print(out, len(got), 'pictures of', end, '%.1f MB' % (os.path.getsize(out) / 1e6))
