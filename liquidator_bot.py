from web3 import Web3
import requests
sess=requests.Session()
from sim_helper import find_best_pair
import os,json,time,urllib.request,urllib.parse
DRY_RUN=not bool(os.environ.get("PK") and os.environ.get("CONTRACT"))
PK=os.environ.get("PK","")
CONTRACT=os.environ.get("CONTRACT","")
TG_TOKEN="9155809972:AAE20A42jR5yCED94t_FUgE9JrCmFNTTVy4"
TG_CHAT=os.environ.get("TG_CHAT","")
d=chr(46);amp=chr(38)
w=Web3(Web3.HTTPProvider("https://arb1"+d+"arbitrum"+d+"io/rpc"));
POOL="0x794a61358D6845594F94dc1DB02A252b5b4814aD"
MC3="0xcA11bde05977b3631167028862bE2a173976CA11"
hot=[u for u,_,_ in json.load(open("hot_targets.json"))]
p=w.eth.contract(address=POOL,abi=[{"inputs":[{"name":"u","type":"address"}],"name":"getUserAccountData","outputs":[{"type":"uint256"}]*6,"stateMutability":"view","type":"function"}])
m=w.eth.contract(address=MC3,abi=[{"inputs":[{"components":[{"name":"target","type":"address"},{"name":"allowFailure","type":"bool"},{"name":"callData","type":"bytes"}],"name":"calls","type":"tuple[]"}],"name":"aggregate3","outputs":[{"components":[{"name":"success","type":"bool"},{"name":"returnData","type":"bytes"}],"name":"returnData","type":"tuple[]"}],"stateMutability":"view","type":"function"}])
def tg(msg):
 try: urllib.request.urlopen(urllib.request.Request("https://tg-jarvis"+d+"bordenis926"+d+"workers"+d+"dev/bot"+TG_TOKEN+"/sendMessage?chat_id="+TG_CHAT+amp+"text="+urllib.parse.quote(msg),headers={"User-Agent":"Mozilla/5.0"}),timeout=6)
 except Exception: pass
CACHE={u:find_best_pair(u) for u in hot[:15]}
print("PRE-CACHED PAIRS:",sum(1 for v in CACHE.values() if v),flush=True)
tg("[CLOUD-SNIPER] Arbitrum Aave V3 Sniper zapushen v oblake 24/7!")
while True:
 try:
  t0=time.time()
  raw=bytes.fromhex(sess.post("https://arb1"+d+"arbitrum"+d+"io/rpc",json={"jsonrpc":"2.0","method":"eth_call","params":[{"to":MC3,"data":m.encode_abi("aggregate3",[[(POOL,True,p.encode_abi("getUserAccountData",[u])) for u in hot]])},"latest"],"id":1}).json()["result"][2:]);out=w.codec.decode(["(bool,bytes)[]"],raw)[0]
  res=sorted([(u,int.from_bytes(r[1][32:64],"big")/1e8,int.from_bytes(r[1][160:192],"big")/1e18) for u,r in zip(hot,out) if r[0]],key=lambda x:x[2])
  print(time.strftime("%H:%M:%S"),"Top:",res[0][0][:10],"Debt:",round(res[0][1]),"HF:",round(res[0][2],5),"Ping:",round((time.time()-t0)*1000),"ms",flush=True)
  for u,debt,hf in res:
   if hf<1.0:
    pair=CACHE.get(u) or find_best_pair(u)
    msg=f"[TURBO] LIQUIDATION! {u} Debt=${debt:.0f} HF={hf:.5f} Pair={pair}"
    print(msg,flush=True)
    if not DRY_RUN and PK and CONTRACT and pair:
     acc=w.eth.account.from_key(PK)
     liq=w.eth.contract(address=Web3.to_checksum_address(CONTRACT),abi=json.load(open("FlashLiquidator.json"))["abi"])
     tx=liq.functions.liquidate(pair[0],pair[1],u,pair[2],pair[3],10000).build_transaction({"from":acc.address,"nonce":w.eth.get_transaction_count(acc.address),"gas":900000,"gasPrice":w.eth.gas_price,"chainId":42161})
     h=w.eth.send_raw_transaction(w.eth.account.sign_transaction(tx,PK).raw_transaction)
     print("SENT_TX:",h.hex(),flush=True);tg("SENT_TX: "+h.hex())
 except Exception as e: print("ERR:",e,flush=True);time.sleep(1)
 time.sleep(0.15)