#!/usr/bin/env python3
import argparse,csv,json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
from averaging_down.engine import load_csv
from averaging_down.portfolio import run_portfolio

def write_csv(path,rows):
    if not rows:
        open(path,"w").close(); return
    with open(path,"w",newline="",encoding="utf-8") as f:
        fields=list(dict.fromkeys(k for row in rows for k in row.keys()))
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description="Multi-symbol portfolio backtest")
    p.add_argument("--data-dir",required=True)
    p.add_argument("--symbols",required=True)
    p.add_argument("--config",required=True)
    p.add_argument("--output",default="results")
    a=p.parse_args()
    with open(a.config,encoding="utf-8") as f: cfg=json.load(f)
    data={}
    for sym in [x.strip().upper() for x in a.symbols.split(",") if x.strip()]:
        path=os.path.join(a.data_dir,sym+".csv")
        if not os.path.exists(path): raise FileNotFoundError(path)
        data[sym]=load_csv(path)
    summary,results,portfolio_curve=run_portfolio(data,cfg["strategy"],cfg["portfolio"])
    os.makedirs(a.output,exist_ok=True)
    with open(os.path.join(a.output,"portfolio_summary.json"),"w") as f: json.dump(summary,f,indent=2)
    write_csv(os.path.join(a.output,"portfolio_equity_curve.csv"),portfolio_curve)
    comparison=[]
    for sym,res in results.items():
        s=res["summary"]; b=s["buy_hold_benchmark"]
        comparison.append({"symbol":sym,"status":s["status"],"additional_buys":s["additional_buys"],
                           "total_buy_cash_outlay":s["total_buy_cash_outlay"],"shares_open":s["shares_open"],
                           "realized_return":s["realized_return"],"unrealized_pnl":s["unrealized_pnl"],
                           "buy_hold_return":b.get("return"),"strategy_minus_buy_hold":s["strategy_vs_buy_hold_return_diff"],
                           "max_position_drawdown":s["max_position_market_value_drawdown"]})
        write_csv(os.path.join(a.output,f"trades_{sym}.csv"),res["events"])
        write_csv(os.path.join(a.output,f"equity_{sym}.csv"),res["curve"])
        with open(os.path.join(a.output,f"summary_{sym}.json"),"w") as f: json.dump(s,f,indent=2)
    write_csv(os.path.join(a.output,"symbol_comparison.csv"),comparison)
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
