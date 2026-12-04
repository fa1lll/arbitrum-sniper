from web3 import Web3
import json
d=chr(46)
w=Web3(Web3.HTTPProvider("https://arb1"+d+"arbitrum"+d+"io/rpc"))
DP="0x69FA688f1Dc47d4B5d8029D5a35FB7a548310654"
ORA="0xb56c2F0B653B2e0b10C9b928C8580Ac5Df02C7C7"
TOKENS=[("WETH","0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",18,500),("WBTC","0x2f2a2543B76A4166549F7aaB2e75Bef0aefC5B0f",8,500),("USDC","0xaf88d065e77c8cC2239327C5EDb3A432268e5831",6,500),("USDCe","0xFF970A61A04b1cA14834A43f5dE4533eBDDB5CC8",6,500),("USDT","0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",6,500),("ARB","0x912CE59144191C1204E64559FE8253a0e49E6548",18,500),("wstETH","0x5979D7b546E38E414F7E9822514be443A4800529",18,100),("weETH","0x35751007a407ca6FEFfE80b3cB397736D2cf4dbe",18,100)]
dp=w.eth.contract(address=DP,abi=[{"inputs":[{"name":"a","type":"address"},{"name":"u","type":"address"}],"name":"getUserReserveData","outputs":[{"type":"uint256"}]*7+[{"type":"uint40"},{"type":"bool"}],"stateMutability":"view","type":"function"}])
ora=w.eth.contract(address=ORA,abi=[{"inputs":[{"name":"a","type":"address"}],"name":"getAssetPrice","outputs":[{"type":"uint256"}],"stateMutability":"view","type":"function"}])
PRICES={addr:ora.functions.getAssetPrice(Web3.to_checksum_address(addr)).call()/1e8 for _,addr,_,_ in TOKENS}
def find_best_pair(user):
 u=Web3.to_checksum_address(user)
 cols,debts=[],[]
 for sym,addr,dec,fee in TOKENS:
  ca=Web3.to_checksum_address(addr)
  r=dp.functions.getUserReserveData(ca,u).call()
  px=PRICES.get(addr,0)
  if r[0]>0 and r[8]: cols.append(((r[0]/(10**dec))*px,sym,ca,dec,fee))
  if r[2]>0: debts.append(((r[2]/(10**dec))*px,r[2],sym,ca,dec,fee))
 if not cols or not debts: return None
 cols.sort(reverse=True); debts.sort(reverse=True)
 d_usd,d_raw,d_sym,d_addr,d_dec,d_fee=debts[0]
 valid_cols=[c for c in cols if c[2]!=d_addr]
 if not valid_cols: return None
 c_usd,c_sym,c_addr,c_dec,c_fee=valid_cols[0]
 cov=int(d_raw*1.005) if d_usd<2000 else d_raw//2
 return c_addr,d_addr,cov,max(c_fee,d_fee),c_sym,d_sym,round(d_usd,1)