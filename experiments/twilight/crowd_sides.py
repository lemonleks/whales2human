"""crowd_sides.py pieces: pieces with more than 4 clicks a second, dawn against each side alone. Not planned"""
import sys,glob
from hole import load,vote
p=sys.argv[1]; f=lambda r:float(r['sperm'])>4*float(r['sec'])
for nm,l in (('S6 685 m',sorted(glob.glob(p+'/s6-near/*.csv'))),('S3 712 m',[p+'/dep01_s3.csv',p+'/dep02_s3.csv']),('S9 1,067 m',[p+'/dep02_s9_2.csv']),('S1, S3 deep',[p+'/%s.csv'%n for n in ('dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1')])): vote(load(l),f,nm)
