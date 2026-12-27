"""spec1.py: event2d 문구"""
C='event2d~common~'
S={}
def one(n,s): S[C+n]=[((0,28,680 if n!='mission_m_escape_ace' else 568,44),s,dict(al='r' if 0 else 'c'))]
for n,s in dict(allied_unit_retreating='아군기 철수',amission_dest_allenemy='적 섬멸',mission_achieve_duty='임무 달성',mission_alive_deftarget='방어 성공',mission_arrive_point='목표 지점 도달',mission_conf_ace='적 에이스기 확인',mission_conf_aimtarget='공격 목표 확인',mission_conf_alliance='원군기 확인',mission_conf_deftarget='방어 목표 확인',mission_conf_enemy='적기 확인',mission_conf_friend='아군기 확인',mission_conf_point='목표 지점 확인',mission_conf_ship='적함 확인',mission_dest_aimtarget='공격 목표 파괴',mission_dest_allenemy='적 섬멸',mission_dest_deftarget='방어 실패',mission_escape_ace='적 에이스기 철수',mission_escape_aimtarget='공격 목표 철수',mission_escape_deftarget='방어 목표 탈출',mission_escape_enemy='적 철수',mission_leave_area='전역 이탈',mission_lost_aimtarget='공격 목표 이탈',mission_m_escape_ace='에이스기 철수',mission_time_over='작전 시간 초과').items(): one(n,s)
G=dict(core='a',th=.93,sl=.2,font='H',al='c')
Y=[(0,81,162,243,325,405,486,567,645),(80,80,80,81,79,80,80,77,83),(295,295,384,295,364,364,295,294,295)]
W=['작전 개시','작전 성공',None,'작전 계속','테스트 개시','테스트 종료','대전 개시','대전 종료','작전 종료']
S[C+'mission_word']=[((0,Y[0][i],Y[2][i],Y[1][i]),s,G) for i,s in enumerate(W) if s]+[((x,162,78,80),s,G) for x,s in zip((0,95,191,289),'작전실패')]
S[C+'mission_word_change']=[((0,0,442,76),'승리 조건 변경',G)]
S[C+'restart']=[((0,0,227,76),'재출격',G)]
W=dict(font='E',al='c')
S[C+'mission_word7']=[((0,34*i,232,34),s,W) for i,s in enumerate(['적기 출현','적함 출현','적 에이스기 출현','목표 출현',None,None,'공격 목표 이탈','방어 목표 파괴','아군기 격추','적 에이스기 이탈','방어 목표 중파']) if s]+[((50,374,265,34),'방어 목표 피해 막심',W)]+[((40,136,86,34),'남은',W),((143,136,40,34),'분',W),((40,170,86,34),'남은',W),((143,170,40,34),'초',W)]
S[C+'mission_word8']=[((0,34*i,232,34),s,W) for i,s in enumerate(['목표 출현','아군 출현','원군 출현','목표 지점 출현','적 에이스기 대파','공격 목표 파괴','방어 목표 탈출','적 에이스기 철수'])]
S[C+'ope_w207']=[((40,68,100,18),'적 출현',W),((30,113,120,18),'적 에이스 출현',W),((30,156,120,18),'아군기 대파',W),((200,113,120,18),'공격 목표 출현',W),((370,113,110,18),'아군기 도착',W)]+[((396,y,40,18),'남은',W) for y in (20,60)]+[((474,20,26,18),'분',W),((474,60,26,18),'초',W)]
K='event2d~skill~'
S[K+'mission_03']=[((356,52,172,42),'적기 출현',W)]
S[K+'skill_word0']=[((13+28*j,26*i,26,26),c,W) for i,w in enumerate(['수복','격정','재기','위압','착란','격앙','불굴','각성','기도','강인',None,'충전']) if w for j,c in enumerate(w)]+[((x,260,w,26),c,W) for (x,w),c in zip(((0,26),(27,26),(54,26)),'재이용')]
S[K+'skill_00']=[((16,226,104,30),'재이용',W)]; S[K+'skill_01']=[((20,218,72,24),'재이용',W)]
S[K+'skill_word']=[((0,0,80,42),'격정',dict(W,core='x')),((0,42,80,42),'격정',W)]
