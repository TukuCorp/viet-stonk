"""vnq.sim: the VN friction engine (owns invariant I2). Nothing public here.

By design D-3 this package exports nothing: the engine lives in
`vnq.sim._internal` and the only public way to run a simulation is
`vnq.trials.run`, which appends a trial-log row before returning (I3).
"""
