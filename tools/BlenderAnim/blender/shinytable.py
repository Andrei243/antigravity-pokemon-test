# shinytable.py: the shiny looks in the games' own colours, written as numbers into Data/shiny-colours.json.
#
#   blender --background --factory-startup --python tools/BlenderAnim/blender/shinytable.py -- [Name...] [--carpathia] [--ours] [--part i/n]
#
# With names (after a species is sculpted again) only their rows are read anew; with none, every model's, some minutes in
# one process: `--part 0/4` to `3/4` in four at once each write a part beside the file, and `--join` puts them in it.
# The pictures are the project's references, outside the repository (REFERENCES, or `references` beside it): the plain 3D
# picture `pokemon/<n>_<Name>_3d.png` and the shiny one `shiny/<n>.png` (`<n>f` a female's) from the PokeAPI sprites
# repository (`other/home`, `other/home/shiny`). They are one picture in two colourings, the same to the pixel. A form
# whose shiny goes by a name of its own is a line of shinytable.tsv: the plain picture, the shiny's name, the model's.
import bpy, numpy as np, sys, os, json, struct, re
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..","..",".."))
def main_checkout(p):                                     # a worktree's models and references are the main checkout's
    i=p.replace("\\","/").find("/.claude/worktrees/"); return p[:i] if i>=0 else p
TOP=main_checkout(ROOT); REF=os.environ.get("REFERENCES",os.path.join(TOP,"..","references")).replace("\\","/")
R=REF+"/pokemon/"; S=REF+"/shiny/"; M=os.path.join(TOP,"built","models").replace("\\","/")+"/"; DATA=os.path.join(ROOT,"PokemonPlatinumEngine","Data"); OUT=os.path.join(DATA,"shiny-colours.json")
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; JOIN="--join" in A; PART=None
if "--part" in A: i=A.index("--part"); PART=tuple(int(x) for x in A[i+1].split("/")); del A[i:i+2]
ONLY={a for a in A if not a.startswith("--")}; CARPATHIA="--carpathia" in A; OURS="--ours" in A
def im(p): i=bpy.data.images.load(p); w,h=i.size; a=np.array(i.pixels[:],np.float32).reshape(-1,4); bpy.data.images.remove(i); return a
AREA={}; KEEP=[]; BW=None
def area(j,B,p,n):
    def rd(i,w):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a["componentType"]]; k=t().itemsize; st=v.get("byteStride",0) or w*k
        raw=np.frombuffer(B,np.uint8,count=(a["count"]-1)*st+w*k,offset=o); return raw[np.arange(a["count"])[:,None]*st+np.arange(w*k)[None]].copy().view(t).reshape(-1,w)
    V=rd(p["attributes"]["POSITION"],3).astype(float); F=rd(p["indices"],1).reshape(-1,3).astype(int) if "indices" in p else np.arange(n).reshape(-1,3); A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/6; w=np.zeros(n)
    for k in range(3): np.add.at(w,F[:,k],A)
    return w+1e-12
def colours(f):
    d=open(f,"rb").read(); n=struct.unpack("<I",d[12:16])[0]; j=json.loads(d[20:20+n]); B=d[28+n:]; body=[]; eyes=[]; tn={}
    for nd in j["nodes"]:
        if "mesh" in nd: tn[nd["mesh"]]=nd.get("name","")
    for mi,m in enumerate(j["meshes"]):
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"]: continue
            a=j["accessors"][p["attributes"]["COLOR_0"]]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); w={"VEC3":3,"VEC4":4}[a["type"]]; t={5121:np.uint8,5123:np.uint16,5126:np.float32}[a["componentType"]]; k=t().itemsize; st=v.get("byteStride",0) or w*k
            raw=np.frombuffer(B,np.uint8,count=(a["count"]-1)*st+w*k,offset=o); idx=np.arange(a["count"])[:,None]*st+np.arange(w*k)[None]; c=raw[idx].copy().view(t).reshape(-1,w)[:,:3].astype(float); c=c/(255 if t==np.uint8 else 65535 if t==np.uint16 else 1)
            c=np.round(np.clip(c,0,1)**(1/2.2)*255); AREA[id(c)]=area(j,B,p,a["count"]); KEEP.append(c); (eyes if tn.get(mi,"").startswith("eyes") or m.get("name","").startswith("eyes") else body).append(c)
    global BW; BW=np.concatenate([AREA[id(c)] for c in body]) if body else None
    return np.concatenate(body) if body else None, np.concatenate(eyes) if eyes else None
SHARE={}
def pick(C,most,reach,share,W=None):                               # the colours that stand for them all, the commonest first
    u,iv,n=np.unique(C.astype(np.int32),axis=0,return_inverse=True,return_counts=True); n=n.astype(float) if W is None else np.bincount(iv.ravel(),W,len(u)); out=[]; total=n.sum(); left=total
    while len(out)<most and left>share*total:
        i=n.argmax(); near=((u-u[i])**2).sum(1)<=reach**2; c=u[i]; out.append(c); SHARE[tuple(c.astype(int))]=n[near].sum()/total; left-=n[near].sum(); n[near]=0
    return np.array(out,float)
def feat(c): c=c/255.0; v=c.max(1); mn=c.min(1); l=c.mean(1,keepdims=True); return np.concatenate([(c-l)/(0.35+0.65*v[:,None])*1.6,v[:,None]*0.42],1)
def hexof(c): return "%02X%02X%02X"%tuple(int(x) for x in c)
# Written by hand: where a colour was paired wrongly, where the two pictures are not one pose, and where the games' shiny
# changes so little that the reader passes it over. A key with a + before it is a pair added, for a colour of too few points to have a row
HANDS={"Grindinel":{"BCD7E8":"3F8A70"},"Racoroi":{"BB6A29":"DDA65C","A75E26":"C98F4A","734220":"8E5E2E"},"Staryu":{"E5C14D":"D9C44F","D8AD3D":"C4AC3C"},"Bascurage":{"+1E333D":"CDBF8A","+234242":"DACD98","+28514D":"E9DDAA","+2F5F59":"F3E9BE","+3C594B":"343A3C","+3D5946":"3B4143","+405D4A":"40474A","+344C41":"2C3133","+293C3B":"2B3032","+3A5543":"7CC52A","334B3B":"6DB226","+213238":"4F8F1F","+2D433B":"5E9E22","+36513F":"5E9E22","+9F304D":"FF6A1E","+3E172A":"A83A14"},"Sandspire":{"BD9563":"BC5743","C6A375":"C9664F","9F7B51":"9E4434","D2B58B":"D67E63","A86541":"F0DFB4","8E7B69":"E6D8B4"},"Patisserene":{"F1EAE6":"EFE4F4","FCF8F5":"FBF5FD","E8E2DE":"E3D5EC","DFD8D5":"D6C6E2","D4CECB":"C6B4D4","C8BFBD":"B6A3C6","BFB8B6":"AC99BD","B6AEAC":"9F8CB0","F9C8D4":"F28C98","F7B2C5":"E86E7C","EFC4B7":"7A4650","F1ABA4":"8A4A54","3D1C24":"A8384C","552532":"C0405A","793346":"F0606C"},"Occulynx":{"2F3D79":"E2C48E","2A376D":"D8B984","23305F":"CBAA76","202A53":"BC9A68","1C2348":"A9885A","4B5687":"EED6A6","3F4A7F":"E8CC9A","4A516F":"D8BC8C","353D5F":"C7A672"},"Tripluma":{"BB9360":"C58C5C","8D6B44":"93633E","BF9F75":"C0AC82","C3604F":"B0596B"},"Mimicedar":{"453529":"3E4426","69645B":"6E5A44","7E796F":"836C52","918C81":"98805F"},"Ossuarion":{"5C6657":"B59A7E","525C52":"A58A70","5D692F":"B0623C","535C2A":"A85C38","464F28":"95502F","3D4623":"84482C","2A2332":"37305C","352C3C":"453C70","2A312E":"4A3F48","3B514B":"5A5C86","9BEAB1":"C2F7F4","85FBAD":"8FE6E6"},"Majesthound":{"DACFC9":"EBE9E6","CCC4BF":"E4E3E1","C3BBB6":"D8D6D5","B3AAA6":"C4C1C2"},"Caldertoise":{"5E3629":"5A3844","533024":"452A35","6F422F":"74505A","8D371C":"7A4A3A","682D2A":"6F9890","97442A":"A7824A","463B39":"5A3A46","332B2A":"42293A","554541":"6E4A56","5B4E4A":"7C5866","66554F":"8A6674"},"Thistlewisp":{"6F9F47":"F0AE8E","4A7839":"9A4B5A","608C54":"8A4654","6B965A":"5A3A48","76A263":"513443","7FA970":"4A2F3E","87AF7C":"452B3A"},"Mirastrich":{"EAA2B3":"C9B7C4","EBB3B2":"D6C7CC","CA8B9A":"A792A6","D79FA5":"B7A3B5","DC90A4":"B3A0B4","AD757F":"4A3468","A89ADF":"6A58A0","9184C1":"5E4F92","AFA4C6":"B5A6D0"},"Bullionaire":{"A5AAA9":"B9B7AE","787E80":"8E9090"},"Suiseiren":{"BEE2F5":"5F86CC","8BC7EB":"4468BE","6DACDC":"35539F","A3D1E9":"5C82CC","ADDDF6":"6E95DA","97CDED":"5076C2","87BEDF":"4063B4","7AB7E2":"3A5CAC","CDEDFC":"7FA2DC","9EDEFF":"B4B6F2"},"Maestrikket":{"83858E":"8E7850","757987":"7E6A46","6C6E76":"745F40","8C8E97":"988158","9698A1":"A58D62","595B64":"6A5438"},"Frostbride":{"5185B7":"3F98A6","9BCEE7":"8EDDD8","73ADD3":"66BCC4","A495CB":"C8CBE2","8F82B1":"B2B6D2","7E6FAB":"9DA2C4","8384B6":"A9AECB","B3D1E9":"A9DFE0","C1D5EB":"BFE4E8","ACC1DC":"A4D2D8","9CB2D1":"8FC0CC","E2EDF7":"E4DCF6","BFC8E6":"D0BEE4"},"Heliolith":{"D36632":"C92A3A","C3592A":"B4202F","974024":"8E1524","A64926":"A01B2A","6A301F":"6A0F1C","B77135":"CBA766","9C602F":"B08C52","91592B":"A58048","E76020":"E6C27A","EF6F25":"F0D08C"},"Reefcrown":{"E96F4F":"EE8E3C","D07B44":"C87A3A","8B994D":"3FB58C","758340":"2F9474","+C9CDEC":"F0D262","+B684DE":"D9A63A","+7FD0CC":"F7EBA0"},"Calderon":{"FA7833":"DE9CEB","ED6530":"D764CF","E7592E":"D748BC","C54525":"A63FB4","FFA732":"FFC65A","FFB23D":"FFD873","8A7973":"B07AD0"},"Pinecitadel":{"A1AAB3":"B9BDC4"},"Wobbulwark":{"99ABC0":"DDD2DE","64778E":"B59FB6","7E92AD":"C9BACB","8B9EB6":"D2C5D3","75889E":"BFAFC1","+FF62A8":"6E1F4E","+F05A9C":"641B46"},"Medusarch":{"DF2246":"49D8A0","A7163B":"1E8A72","FFB8C5":"CDF9E8","647FC1":"8C90DC","5E3E97":"A3D2C6","55478E":"4A6488"},"Pincerex":{"8F595F":"7E8C74","852533":"C47A32","4F3E3E":"C6C4BC","6B5456":"B09A78"},"Abyssolux":{"50D4D9":"EE5426"},"Raysail":{"CDD8F2":"CBEFE8","9EBCE7":"8FD0CC","B0CAE9":"AADDD6","BBD1EB":"B4E2DA"},"Lancerow":{"DCD1AB":"E2B670","D2C09B":"DBA95C","A58E78":"D08A4A","7B6A59":"A0622E"},"Naiadeon":{"D2E7ED":"F3D6EE","AADCD3":"EFC9DF","C1EAE2":"F9E2EE","A8B8BB":"D9B4D3"},"Glacirune":{"55367B":"4A2470","59EC9B":"F05CC0","54657D":"6B2F7C","6F9EA3":"C24FAE","3C4878":"3B2163","29466A":"4A1F5E"},"Simitorrent":{"46B6A7":"2FA9A6","6EDBCA":"45C2BF","33A299":"2B8F95","4199BF":"2AA9B4","4CA4C7":"33B6BC","379DA7":"2B8F95"},"Carrionqueen":{"584E5D":"A03848","494A53":"8E3345","332B28":"5E473C"},"Throjutsu":{"703E4D":"7E2C22","562F3B":"5E211C","864B58":"94372A","7B4552":"8A3226","613542":"6A261F"},"Somnarna":{"E5A1C7":"4E8BA0","D9A0D0":"43798F","D87AAF":"C078B8","B889F2":"7D5BB8","C89FF6":"8A68C4","DFA9E7":"EEB4C4"},"Xurkigrove":{"2A2C31":"2B5C9C","33363C":"326CAE","1D1E22":"1C3866","3D424A":"4384C6","4A5059":"5E9FDA","515861":"6AA9DE","95593D":"9A5A38","875037":"8A4E32"},"Claysteed":{"4B3E35":"A56C22","2F2923":"14283E","6A5545":"D0705A","7A6753":"E8806A","725F4C":"E07A64","594433":"C07A3A","846F5A":"F4937C","8F412D":"C96A52","994D36":"D0705A"},"Lumishroom":{"B3FFAD":"C4F5A8","8E81B3":"D9C9A0","8B7F97":"9A7650","9574B7":"E0C08E","8C659C":"B0602C","507259":"7A8A3E","75976A":"A9923A","5A7B5F":"B5702B","64886A":"B87A2E","85AB77":"D49A3C","5F3294":"D9911F","542B88":"B86E1C","49277E":"A25A18","67379D":"E09C24","7746AF":"F0AE30","703EA7":"E9A52A"},"Lelenui":{"CB4BA5":"B0186F","F06CBF":"D42A88","F586CA":"E0459A","ED79C7":"D83C92","F49ED7":"E86AB0","DD5EB4":"C23A88","FFDCF5":"3A2A38"},"Ziggurak":{"4B4A43":"3A4152","39393E":"2C3340","333132":"2A303C","59584D":"3F4556","5D5B5B":"4A5166","62473B":"343A4A"},"Glacivolt":{"D5E7F1":"D8CFEA","E2ECF2":"E6E1F0","C8DFEB":"C4BBD8","C0D6E2":"B5ADC8","B3D1E1":"9FA3BC","+FDF26A":"D4D7D6","+FCDE36":"C6C9C9","+CCBA88":"5F6C76","+B0A06E":"4C5862","+84784E":"3E4A53","+D2B42A":"A6A9AB"},"Heartreef":{"D87F9B":"B98ACB"},"Cobaltarch":{"+8C959F":"C6BE6C","+DEE4EA":"EEE9AE","+575D66":"7C783A","+666B73":"A39D52","+949AA2":"D6CD84","+444850":"68642F"},"Glacitadel":{"263E61":"1A2523","2F4C71":"2A3A36","1F324F":"131A19","1C2A43":"101615","2ACFF2":"FFBC2E","1B88C3":"D98E24","3C7D9D":"6F8F86","+9DF4FF":"FFE88E","+244B77":"4A3C16"},"Borealosaur":{"5D7F91":"35445F","60889B":"3A4A66","6799AD":"C5D4E5","6BA2B8":"D2DEEB","92C2D2":"EAF1F8","63777F":"2F3D59","B2CBD7":"DCE6F0","A4BECB":"CFDBE8","95B7C7":"BFCEDF","91ADBB":"B4C4D7","59646A":"2B3850","616C71":"35445F","4C565B":"232F45","434C52":"1E293D","57DDA1":"F0B45A","3BD595":"D99A48"},"Dunsprawl":{"FBF1C5":"F6EDB4","C1B79F":"DDB4A2","B2A790":"CDA08F","A19681":"BC8E7E","8E7E66":"9C7264","8E8472":"A07C78"},"Flamenkick":{"F09FB4":"6A549E","C84D7F":"7A2348","BD3D71":"6B1D40","AD3F69":"5E1938","D87E97":"8F7DB8","+E6645C":"F3A63C","+EC6C62":"F6B04A"},"Shriekpuff":{"B3A3DD":"7B4A9D","BBACE2":"8755A8","CCBEED":"9A68BA","A898D4":"6C3E8C","C3B5E7":"915FB1","9787C7":"5C327C","D8B3DC":"B27CC6","F3CAD7":"E2CBEE","FAD9E3":"EEDDF6","E9BFCE":"D3B2E4","+6B4634":"B3203A","+805648":"DB3A55","+A87B66":"F2768A"},"Duskphoenix":{"3F3C65":"F2A422","353251":"E48E1D","4A4676":"FFB637","544F86":"FFC447","5B5791":"FFCE58","66609E":"FFD765","2E2B47":"C46F18","6C6974":"C7431F","898690":"DE5F31","3D246F":"C1361D"},"Spectrevix":{"B8BECB":"D2CEE2","C1C7D6":"DBD7EB","AFB5C5":"C7C2DB","A3A9B8":"B1ABC9","CACFDD":"E3DFF1","C7BDC8":"D6D0E6","D0C7D2":"DCD6EC","DEC2C9":"DCCFF0","DDCEDA":"E1D9F1","D29DA4":"C0A3E1","D6B3B8":"CDB8EA","EABFC1":"CEADF1","E6B2B5":"BF9AEB","E9AAAA":"AD7EE5","E49197":"9D76D5","E29C9E":"9667D8"},"Phalanxion":{"FFE46F":"F2C445","EDD466":"DDAD31","+F6DC6A":"E9BA3A"},"Duneconda":{"AB8351":"43474A","BC9B76":"5A5F62","C3A482":"6C7174","B49066":"4F5457","A17B4D":"3C4043","966D45":"2F3335","7E6040":"2A2D30","896944":"34383B","9D7D5C":"54595C"},"Fezantessa":{"5CE365":"E9A92E","8BF27B":"F6C850","439D50":"CFC8DE","55BB5C":"F1EDF6","3E3346":"A85A24","993283":"D8339E","83336F":"D8389E","2E2633":"7E431E","2F353A":"332C5E","3E484D":"443C76","334C47":"8A2E70"},"Clodkaiser":{"7E6F5F":"8F88BC","4B3E3D":"342D5C","302C17":"3E1430","3A351C":"4B183A","423D23":"561C42","514B2B":"63204A"},"Brioschund":{"+855226":"A02868","+5E3410":"651440","+A8784A":"D4508E","+8E5E4C":"7A4A3A","+4A2A20":"45241C","+2C1712":"2A1510"}}
HAND={"Floette-Eternal":{"406ACF":"E39AA2","2E51AF":"C57C88","4F71D0":"E3A0A8","7C90D5":"EAB6BA","95A3D8":"EEC6C8"},"Floette-Mega":{"3E77D7":"A6DCDC","406ACF":"E39AA2","2E51AF":"C57C88","4E71D0":"E3A0A8","617DD2":"B4D8DC","9CA9DB":"D3E8E8","A8B3DE":"D8EAEA"}}
SMALL={"Zimbrel":{"E1BE84":"C4662F","ECCF99":"D67A3E","E3C593":"CB6E36","F0D6A5":"DE8A4C","C2A17D":"9C5730","D9B57E":"B85F2D","C9A272":"A85629","A77F50":"8A4724","D1AB78":"B05A2B"},
       "Meduzel":{"C3D5E7":"2F8E7C","DBE7F1":"45A58E","BEC9E4":"2F8E7C","CEDCEB":"3C9C86","ADC2DA":"277B6C","AAD8E4":"57B79A","94ADD1":"226D61","BCBCE2":"2C8575","A7B2D0":"277B6C","FBFEFF":"A9E2C4","C8B7CF":"E27C5E","A78FD7":"D9663F","B9AFDF":"EA8C68","9E95BF":"C96A4C"},
       "Meduzaur":{"D2DCF6":"3F9E8A","B2C7EB":"2F8A7A","BED5F2":"379483","A9BAE7":"2A8071","C8C7F0":"4AA993","95D0E7":"5CBBA0","6F6BB3":"1F5F57","6E77BB":"226B61","7359AC":"8C3A30"},
       "Calutregal":{"F08879":"3E9E78","F7A693":"63B98F","F39584":"4FAA82","E68273":"358C6A","F3AF9F":"78C49C","8DDECA":"E9DFA8"},"Tambalet":{"996132":"7A2630","934130":"6B1F2A","7D3325":"5A1A24"},
       "Furtunaur":{"5CCAFF":"FFC84A","339AD5":"E09A3A","A7E7FF":"FFEBB0"},"Diancie-Mega":{"E3E7F2":"FBD5EA","F8F8FC":"FFF1F9","E5D8EA":"F6CDE4"},"Oinkologne":{"6A5E71":"F9CBE3","4B3D59":"F3B4D6","5E5268":"F5BFDC","554860":"F4B9D8"},"Avalugg-Hisui":{"D1E7F6":"A9DDF2","C2DEF3":"98D2EC","E7ECF3":"C9ECF9"},"Carkol":{"323035":"322B2A","424046":"443A37"},"Reuniclus":{"58A87B":"BFDCE2"},"Passimian":{"ED7F3B":"B5803C"},
       "Tandemaus":{"BFC9E1":"E9DCC8","D0D6E5":"EFE6D8"},"Maushold":{"BFC9E1":"E9DCC8"},"Maushold-Family-Of-Three":{"BFC9E1":"E9DCC8","DCDFE8":"EFE6D8"},"Charcadet":{"F8D135":"4FC8F5","C3291C":"1E6FD8"},"Armarouge":{"FFF05A":"6FD0FF"},"Ceruledge":{"F7F5FC":"FFCF7A"}}
def cut_out(p):
    """A drawing on white, its background made clear (the white that reaches its edge) and its ink with it: a dark line is no colour of the creature's, a dark patch is."""
    i=bpy.data.images.load(p); i.scale(480,480); a=np.array(i.pixels[:],np.float32).reshape(480,480,4); bpy.data.images.remove(i); w=a[...,:3].min(2)>.93; bg=np.zeros_like(w); bg[0],bg[-1],bg[:,0],bg[:,-1]=w[0],w[-1],w[:,0],w[:,-1]
    while True:
        n=bg.copy(); n[1:]|=bg[:-1]; n[:-1]|=bg[1:]; n[:,1:]|=bg[:,:-1]; n[:,:-1]|=bg[:,1:]; n&=w
        if (n==bg).all(): break
        bg=n
    d=a[...,:3].max(2)<.24; c=np.pad(d.astype(float),4).cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0))); m=c[9:,9:]-c[:-9,9:]-c[9:,:-9]+c[:-9,:-9]; e=bg.copy(); e[1:]|=bg[:-1]; e[:-1]|=bg[1:]; e[:,1:]|=bg[:,:-1]; e[:,:-1]|=bg[:,1:]
    a[...,3]=np.where(e|(d&(m<48)),0,1); return a.reshape(-1,4)
def row(name,num,f,note):
    """A model's row, or None with the reason noted."""
    female=name.endswith("+f"); drawn=os.path.isabs(f); f=f if drawn else R+f; sf=num if drawn else S+num+("f" if female else "")+".png"; g=M+name+".glb"
    if not os.path.exists(g): g=M+name.replace(":","")+".glb"
    if not os.path.exists(sf) or os.path.getsize(sf)<500 or not os.path.exists(g): note.append(name+" no picture"); return None
    a,b=(cut_out(f),cut_out(sf)) if drawn else (im(f),im(sf))
    if a.shape!=b.shape: note.append(name+" size"); return None
    al=1 if drawn else ((a[:,3]>.98)==(b[:,3]>.98)).mean()          # a drawing's shiny is its own picture recoloured, looked at when it was made
    if al<.985:                                               # the same picture at another size: both cut to their outline
        def fit(x):
            n=int(len(x)**.5); x=x.reshape(n,n,4); m=x[...,3]>.98; y=np.where(m.any(1))[0]; z=np.where(m.any(0))[0]; q=(np.arange(320)+.5)/320
            return x[(y[0]+q*(y[-1]+1-y[0])).astype(int)][:,(z[0]+q*(z[-1]+1-z[0])).astype(int)].reshape(-1,4)
        a,b=fit(a),fit(b); al=((a[:,3]>.98)==(b[:,3]>.98)).mean(); al=1 if al>.94 else al
    if al<.985: note.append(name+" %.3f"%al); return None
    ok=(a[:,3]>.98)&(b[:,3]>.98); P,Q=a[ok,:3]*255,b[ok,:3]*255
    if len(P)>24000: s=np.random.RandomState(1).choice(len(P),24000,False); P,Q=P[s],Q[s]
    body,eyes=colours(g)
    if body is None: note.append(name+" no colours"); return None
    C=pick(body,26,13,.003,BW); 
    if eyes is not None: E=pick(eyes,12,20,.03); C=np.concatenate([C]+[e[None] for e in E if ((C-e)**2).sum(1).min()>200])
    FP=feat(P); rows=[]; SHARE.clear(); K=len(pick(body,26,13,.003,BW)); sh=np.array([SHARE[tuple(c.astype(int))] for c in C[:K]]); SHARE.clear()
    J=np.concatenate([P,Q],1)//10*10+5; G=pick(J,*((44,26,.004) if drawn else (22,30,.02))); gs=np.array([SHARE[tuple(c.astype(int))] for c in G]); lab=((J[:,None]-G[None])**2).sum(2).argmin(1); gs=np.bincount(lab,minlength=len(G))/len(J); GF=feat(G[:,:3])
    D=((feat(C[:K])[:,None]-GF[None])**2).sum(2); eps,rho=.006,.4; KK=np.exp(-D/eps)+1e-30; a_=sh/sh.sum(); b_=gs/gs.sum()+1e-6; u_=np.ones(K); v_=np.ones(len(G)); fi=rho/(rho+eps)
    for _ in range(300): u_=(a_/(KK@v_))**fi; v_=(b_/(KK.T@u_))**fi
    PL=u_[:,None]*KK*v_[None]
    for ci,c in enumerate(C):
        if ci>=K and (c.max()<70 or c.min()>225): rows.append((c,c)); continue       # an eye's ink and its white stay
        d=((FP-feat(c[None]))**2).sum(1); n=0
        if ci<K:
            on=PL[ci]>=.5*PL[ci].max(); near=D[ci]<=D[ci].min()+.004
            if sh[ci]<.05 and D[ci][on].min()>D[ci].min()+(.004 if drawn else .03) or c.min()>185 and c.max()-c.min()<26 and sh[ci]<.2: on=near      # a small colour, and a white, go by themselves
            d=np.where(on[lab],d,9.0)               # only where the whole palettes, paired by the area they cover, put it
        for r in ((.05,.09,.15,.25,.4,.7) if ci<K else (.05,.09)):
            w=np.exp(-d/(r*r)); n=w.sum()
            if drawn and ci<K and sh[ci]<.06 and c.max()-c.min()>.4*c.max(): w=w*((Q.max(1)-Q.min(1))/np.maximum(Q.max(1),1)+.03)**2       # a small vivid mark: read where its shiny is vivid, not at its pale rim
            if n>=(max(10,.15*sh[ci]*len(P)) if ci<K else 10): break
        if n<10: rows.append((c,c)); continue
        lum=lambda x: x@np.array([.3,.59,.11])
        def med(X): o=np.argsort(X); k=np.cumsum(w[o]); return X[o][np.searchsorted(k,k[-1]/2)]
        p=np.array([med(P[:,i]) for i in range(3)]); q=np.array([med(Q[:,i]) for i in range(3)])
        if abs(p-q).max()<7: rows.append((c,c)); continue
        lum=lambda x: x@np.array([.3,.59,.11]); k=np.clip((lum(c)+12)/(lum(p)+12),.6,1.7); t=np.clip(q*k,0,255)
        if c.max()<60 and not (drawn and ci<K and sh[ci]>.2): t=np.clip(t*min(1,(lum(c)+16)/(lum(t)+1e-3)),0,255)             # what is nearly black stays nearly black
        if c.min()>232 and t.min()>222: t=c
        rows.append((c,t))
    big=[i for i in range(min(K,len(rows))) if sh[i]>=.05]             # a small colour beside a great one is its shade, and goes with it
    for i in range(min(K,len(rows))):
        if sh[i]<.05 and big:
            j=min(big,key=lambda q:((C[q]-C[i])**2).sum()); e=np.sqrt(((C[j]-C[i])**2).sum())
            if e<42: k=np.clip((lum(C[i])+12)/(lum(C[j])+12),.6,1.6); rows[i]=(C[i],C[i] if (rows[j][0]==rows[j][1]).all() else np.clip(rows[j][1]*k,0,255))
    if name in HANDS: rows=[(c,np.array([int(HANDS[name]["%02X%02X%02X"%tuple(c.astype(int))][q:q+2],16) for q in (0,2,4)],float)) if "%02X%02X%02X"%tuple(c.astype(int)) in HANDS[name] else (c,t) for c,t in rows]
    rows+=[tuple(np.array([int(w[q:q+2],16) for q in (0,2,4)],float) for w in (k[1:],v)) for k,v in HANDS.get(name,{}).items() if k[0]=="+"]        # a colour the reader left out, too little of it
    return " ".join("%02X%02X%02X%s"%(*c.astype(int),"" if (c==t).all() else ">%02X%02X%02X"%tuple(np.round(t).astype(int))) for c,t in rows)
names={}; OWN=set()
for f in sorted(os.listdir(R)):
    m=re.match(r"^(\d+)_(.+)_3d\.png$",f)
    if m: names[{"Type Null":"Type: Null"}.get(m[2],m[2])]=(m[1],f)
for l in open(os.path.join(HERE,"shinytable.tsv"),encoding="utf8"):
    a=l.rstrip("\n").split("\t"); names[a[2]]=(a[1],a[0])
CARP=os.path.join(ROOT,"docs","art","reference","gemini","carpathia")            # Carpathia's own: Gemini's drawings of them, and of their shinies
for f in sorted(os.listdir(CARP)):
    m=re.match(r"^\d+-(Carpathian-)?(.+)\.jpg$",f)
    if m: names[m[2]+("-Carpathia" if m[1] else "")]=(os.path.join(CARP,"shiny",f),os.path.join(CARP,f))
for d in ("kanto","johto","hoenn","sinnoh","unova","kalos","alola","galar","paldea"):       # the evolutions of our own past level 100, by region: Gemini's drawings the same way
    D=os.path.join(os.path.dirname(CARP),d)
    for f in sorted(os.listdir(D+"/shiny")) if os.path.isdir(D+"/shiny") else []:
        m=re.match(r"^\d+-(.+)\.jpg$",f)
        if m and os.path.exists(os.path.join(D,f)): names[m[1]]=(os.path.join(D,"shiny",f),os.path.join(D,f)); OWN.add(m[1])
species=json.load(open(os.path.join(DATA,"species.json"),encoding="utf8")); num={}
for s in species:
    num[s["name"]]=s["dexNumber"]
    for f in s.get("forms") or []: num[f["name"]]=s["dexNumber"]
names={n:v for n,v in names.items() if n.replace("+f","") in num}; table=json.load(open(OUT,encoding="utf8")) if os.path.exists(OUT) else {}; note=[]; got={}
if JOIN:
    for i in range(64):
        p=OUT.replace(".json",f".part{i}.json")
        if os.path.exists(p): got.update(json.load(open(p,encoding="utf8"))); os.remove(p)
else:
    for i,(n,(k,f)) in enumerate(names.items()):
        if ONLY and n not in ONLY or CARPATHIA and (not os.path.isabs(f) or n in OWN) or OURS and n not in OWN or PART and i%PART[1]!=PART[0]: continue
        r=row(n,k,f,note)
        if r: got[n]=r
if PART: json.dump(got,open(OUT.replace(".json",f".part{PART[0]}.json"),"w",encoding="utf8"),ensure_ascii=False); print("SHINY part",PART,len(got),"rows; without:",note); sys.exit()
for n,h in HAND.items():
    if ONLY and n not in ONLY: continue
    b,_=colours(M+n+".glb"); got[n]=" ".join(hexof(c)+(">"+h[hexof(c)] if hexof(c) in h else "") for c in pick(b,26,13,.004))
for n in got:
    if n.startswith("Vivillon"): SMALL[n]={"B0B0B6":"F2F2F4","4B4B53":"8E8F8E"}
    if n in SMALL: got[n]=" ".join(w[:6]+">"+SMALL[n][w[:6]] if w[:6] in SMALL[n] else w for w in got[n].split())
table.update(got)
for n in num:                                              # a Mega Dynamax form: its Mega's row, and what its Max energy adds in its own colours
    tale=n.endswith("-Tale")                               # and a creature in its Tale the same: its own row, and what the Tale puts on it
    if not (tale or n.endswith("-Mmax")) or not os.path.exists(M+n+".glb") or ONLY and n[-4:] not in ONLY and n not in ONLY and n[:-5] not in ONLY: continue
    base=table.get(n[:-5]) or (None if tale else table.get(n.split("-Mega")[0]))
    if not base: continue
    P=[np.array([int(w[i:i+2],16) for i in (0,2,4)],float) for w in base.split()]; b,_=colours(M+n+".glb"); table[n]=base+"".join(" "+hexof(c) for c in pick(b,40,13,.003) if min(((c-p)**2).sum() for p in P)>400)
table={n:r for n,r in table.items() if ">" in r or n=="Minior"}         # a picture that is only the plain one again (Minior's shell is, in the games)
table=dict(sorted(table.items(),key=lambda kv:(num[kv[0].replace("+f","")],"-" in kv[0],kv[0])))
open(OUT,"w",encoding="utf8",newline="\n").write("{\n"+",\n".join(f"  {json.dumps(k,ensure_ascii=False)}: {json.dumps(v)}" for k,v in table.items())+"\n}\n"); print("SHINY",len(got),"read,",len(table),"rows; without:",note)
