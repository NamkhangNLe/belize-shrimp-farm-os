"""ML pipeline. Synthetic priors labeled; never claim farm-trained at n=0.
State-space biomass, GP spatial DO, conformal intervals, Bayesian calibration, economics."""
import math
# --- Bayesian calibration: posterior over correction factor, shrunk to prior 1.0
def bayesian_calibration(ratios,prior_mean=1.0,prior_weight=2.0):
    n=len(ratios)
    if n==0: return {"factor":prior_mean,"n":0,"state":"collecting","ci90":(0.6,1.4)}
    post=(prior_mean*prior_weight+sum(ratios))/(prior_weight+n)
    # Prior variance floor: one harvest must not claim a tight CI.
    var=max(sum((r-post)**2 for r in ratios)/max(1,n),0.04)/(n+prior_weight)
    sd=max(math.sqrt(var),0.15/math.sqrt(n))
    return {"factor":post,"n":n,"state":"calibrated" if n>=3 else "collecting",
            "ci90":(post-1.645*sd,post+1.645*sd)}
# --- State-space biomass filter: latent log-biomass, weak signals fused by precision
def biomass_filter(signals,prior_log_kg,prior_var=1.0):
    """signals: list of (log_kg_estimate, variance). Inverse-variance fusion (not a
    Kalman filter: no growth/mortality dynamics yet). kg = lognormal mean."""
    if not math.isfinite(prior_log_kg) or not math.isfinite(prior_var) or prior_var<=0:
        raise ValueError("prior_log_kg finite and prior_var > 0 required")
    prec=1/prior_var; mean=prior_log_kg*prec
    for est,var in signals:
        if not math.isfinite(est) or not math.isfinite(var) or var<=0:
            raise ValueError("signal estimates finite and variances > 0 required")
        prec+=1/var; mean+=est/var
    mean/=prec; var=1/prec
    return {"kg":math.exp(mean+var/2),"median_kg":math.exp(mean),"log_kg":mean,"sd_log":math.sqrt(var),
            "ci90_kg":(math.exp(mean-1.645*math.sqrt(var)),math.exp(mean+1.645*math.sqrt(var))),
            "n_signals":len(signals)}
# --- Spatial DO: RBF kernel (Nadaraya-Watson) regression, not a true GP with uncertainty widening from stations
def gp_do(stations,query,length_scale=0.35,noise=0.05,prior=5.0):
    """stations: [(x,y,do)] normalized pond coords. query:(x,y)"""
    if not stations: return {"do":prior,"sd":1.5,"state":"collecting"}
    def k(a,b): return math.exp(-((a[0]-b[0])**2+(a[1]-b[1])**2)/(2*length_scale**2))
    # simple kernel-weighted mean + distance-based sd (Nystrom-free, Pi-friendly)
    ws=[k((x,y),query) for x,y,_ in stations]; sw=sum(ws)+noise
    mean=(sum(w*d for w,(_,_,d) in zip(ws,stations))+noise*prior)/sw
    nearest=max(ws)
    sd=0.3+1.2*(1-nearest)
    return {"do":mean,"sd":sd,"p_below_4":0.5*(1+math.erf((4-mean)/(sd*math.sqrt(2))))}
# --- Conformal intervals from past residuals
def conformal_interval(prediction,residuals,alpha=0.1):
    if not 0<alpha<1: raise ValueError("alpha within (0,1) required")
    if not residuals: return {"lo":prediction*0.6,"hi":prediction*1.4,"state":"collecting","n":0}
    min_n=math.ceil(1/alpha)-1  # finite-sample coverage: alpha=0.1 -> 9, 0.05 -> 19
    if len(residuals)<min_n:
        q=max(abs(r) for r in residuals)
        return {"lo":prediction-q,"hi":prediction+q,"state":"collecting","n":len(residuals),"q":q,
                "note":f"n<{min_n} for alpha={alpha}: max-residual band, not conformal"}
    s=sorted(abs(r) for r in residuals)
    idx=min(len(s)-1,math.ceil((len(s)+1)*(1-alpha))-1)
    q=s[idx]; return {"lo":prediction-q,"hi":prediction+q,"state":"conformal","n":len(s),"q":q}
# --- Economics bet
def economics_bet(cost_usd,gain_kg_low,gain_kg_high,price_per_kg,cash_available=None):
    expected=(gain_kg_low+gain_kg_high)/2
    breakeven=cost_usd/price_per_kg if price_per_kg else float("inf")
    roi=(expected*price_per_kg-cost_usd)/cost_usd if cost_usd else None
    if cash_available is not None and cost_usd>cash_available: decision="skip_cash"
    elif gain_kg_low>breakeven: decision="do"
    elif gain_kg_high>breakeven: decision="test_small"
    else: decision="skip"
    return {"expected_gain_kg":expected,"breakeven_kg":breakeven,"roi":roi if cost_usd else None,"decision":decision}
# --- Synthetic demo, labeled
SYNTHETIC_DEMO={"synthetic":True,"note":"DEMO ONLY, not farm data",
 "stations":[(0.1,0.5,5.8),(0.5,0.5,4.6),(0.9,0.5,3.7)],
 "signals":[(math.log(800),0.4),(math.log(650),0.8)],"prior_log_kg":math.log(700)}
def demo():
    d=SYNTHETIC_DEMO
    return {"synthetic":True,"biomass":biomass_filter(d["signals"],d["prior_log_kg"]),
            "far_corner_do":gp_do(d["stations"],(0.95,0.9)),
            "calibration":bayesian_calibration([]),
            "bet":economics_bet(300,20,80,6.0,cash_available=1000)}
