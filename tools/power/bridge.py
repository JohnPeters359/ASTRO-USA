"""Change the heat recovery boundary first, holding earlier gains and equipment fixed."""
from loads import *
changes=[]
for w in th.worlds:
    for d,dm in zip(depths,th.depths):
        fields=th.wall(w,dm)
        base=th.balance('ZR7',w,fields)
        full,_,_=network(w,d,fields,base,'Full',p08=False)
        revised,_,_=network(w,d,fields,base,'Full')
        heat,cool=base['raw'],base['zoneCool']
        local=(heat-np.minimum(heat,.75*cool)+cool/3).sum(0)
        new=full['trim']+full['cool']
        remote=full['ground']+full['yard']
        nonplant=full['load']-new-full['pump']-remote
        delta=[base['supply'],local-base['electric'],nonplant-(base['supply']-base['electric']),new-local,full['pump'],remote,full['loss']]
        assert np.allclose(sum(delta),full['source'])
        changes.append([w,d,*[x.mean()*8.76 for x in delta+[revised['source']-full['source'],revised['source']]]])
save('Annual-bridge','World,Cover in,Stage 15 MWh,Local recovery change MWh,Equipment change MWh,HVAC gain response MWh,Transport MWh,Ground and yard MWh,Conversion loss MWh,P08 closures incl conversion MWh,Stage 16 MWh',changes)
