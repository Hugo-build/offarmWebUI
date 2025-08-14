#from dataclasses import dataclass
from pydantic.dataclasses import dataclass
from typing import Optional
import numpy as np
import json
import os


print(os.getcwd())

def printTypeOfAttrs(obj):
    for attr, value in obj.__dict__.items():
        print(f"{attr}: {type(value)}")


@dataclass
class Current:
    vel:      list[float]
    zlevel:   list[float]
    wakeRatio:float
    propDir:  float

    def __post_init__(self):
        # Validate data
        if len(self.vel) != len(self.zlevel):
            raise ValueError("vel and zlevel arrays must have the same length")
        if not 0 <= self.wakeRatio <= 1:
            raise ValueError("wakeRatio must be between 0 and 1")
        if not 0 <= self.propDir <= 360:
            raise ValueError("propDir must be between 0 and 360 degrees")
        
        # ndarrayfy lists
        self.vel = np.array(self.vel).reshape(-1,1)
        self.zlevel = np.array(self.zlevel).reshape(-1,1)


@dataclass
class Wave:
    specType: str
    Hs:       float
    Tp:       float
    gamma:    float
    propDir:  float
    dfreq:    float
    domega:   float
    omegaVec: list[float]
    dirVec:   list[float]
    k:        list[float]
    kX:       list[float]
    kY:       list[float]
    Szz:      list[float]
    SzzDir:   list[float]

    ZaCal:    list[float]
    omegaCal: list[float]
    phaseCal: list[float]
    kXCal:    list[float]
    kYCal:    list[float]

    def __post_init__(self):
        # ndarrayfy lists
        self.omegaVec = np.array(self.omegaVec).reshape(-1,1)
        self.dirVec = np.array(self.dirVec).reshape(-1,1)
        self.k = np.array(self.k).reshape(-1,1)
        self.kX = np.array(self.kX).reshape(-1,1)
        self.kY = np.array(self.kY).reshape(-1,1)
        self.Szz = np.array(self.Szz).reshape(-1,1)
        self.SzzDir = np.array(self.SzzDir).reshape(-1,1)
        self.ZaCal = np.array(self.ZaCal).reshape(-1,1)
        self.omegaCal = np.array(self.omegaCal).reshape(-1,1)
        self.phaseCal = np.array(self.phaseCal).reshape(-1,1)
        self.kXCal = np.array(self.kXCal).reshape(-1,1)
        self.kYCal = np.array(self.kYCal).reshape(-1,1)


@dataclass
class Wind:
    tFrames: list[float]
    vel:     list[float]
    meshPos: list[float]
    propDir: float


@dataclass
class Env:
    current: Current
    wave: Wave
    wind: Optional[Wind] = None

    @classmethod
    def from_dict(cls, dict):
        return cls(
            current=Current(**dict["current"]),
            wave=Wave(**dict["wave"]),
            wind=Wind(**dict["wind"]) if "wind" in dict else None
        )


@dataclass 
class WaveTrans1st:
    dirVec:           list[float]   # direction vector
    Ndir:             int          # number of direction
    periodVec:        list[float]   # period vector
    omegaVec:         list[float]   # omega vector
    Nomega:           int          # number of omega
    Xamp:             list[list[list[float]]]   # amplitude of each direction
    phase:            list[list[list[float]]]   # phase of each direction
    
    def __post_init__(self):
        # ndarray-ify lists
        self.dirVec = np.array(self.dirVec).reshape(-1,1)
        self.periodVec = np.array(self.periodVec).reshape(-1,1)
        self.omegaVec = np.array(self.omegaVec).reshape(-1,1)
        self.Xamp = np.array(self.Xamp)
        self.phase = np.array(self.phase)


@dataclass
class FloatBody:
    name:             str
    MM:               list[list[float]]   # mass matrix
    MMaInf:           list[list[float]]   # added mass matrix
    BBlin:            list[list[float]]   # linear damping matrix
    CClin:            list[list[float]]   # linear restoring matrix
    ZCOG:             float                 # center of gravity
    fairleadPos_init: list[list[float]]     # initial fairlead position
    fairleadIndex:    list[int]             # index of fairlead

    calDoF:             int                   # DoFs to be calculated
    AlineSlave:         list[int]             # index of attached line
    SlineSlave:         list[list[int]]       # index of shared line

    attachNodePos_init: list[list[float]]   # initial position of each attach node
    attachNodePos:      list[list[float]]   # position of each attach node
    attachNodeVec:      list[list[float]]   # vector of each attach node
    attachNodeArea:     list[float]         # area of each attach node
    attachNodeCd:       list[float]         # drag coefficient of each attach node
    #attachNodeCl:       
    # Optional[list[float]]=None            # lift coefficient of each attach node
    
    ElType:           list[str]    # type of each element
    ElIndex:          list[list[int]]    # index of each element

    #waveTrans1st:     WaveTrans1st # first order wave exitation transfer function data

    def __post_init__(self):
        # ndarray-ify lists
        self.MM = np.array(self.MM)
        self.MMaInf = np.array(self.MMaInf)
        self.BBlin = np.array(self.BBlin)
        self.CClin = np.array(self.CClin)
        self.fairleadPos_init = np.array(self.fairleadPos_init)

        self.attachNodePos_init = np.array(self.attachNodePos_init)
        self.attachNodeVec = np.array(self.attachNodeVec)
        self.attachNodeArea = np.array(self.attachNodeArea).reshape(1,-1)
        self.attachNodeCd = np.array(self.attachNodeCd).reshape(1,-1)

        if self.fairleadPos_init.shape != (3,len(self.fairleadIndex)):
            raise ValueError("fairleadPos_init must be a 3xNfairlead matrix")
        if self.attachNodePos_init.shape[0] !=  3:
            raise ValueError("attachNodePos_init must be a 3xNattachNode matrix")
        if self.attachNodeVec.shape[0] != 3:
            raise ValueError("attachNodeVec must be a 3xNattachNode matrix")
        
        print("Have instanced the json dict --> FloatBody dataclass")


@dataclass
class Vessel(FloatBody):
    pass


@dataclass
class OffSys:
    nbod:             int
    nDoF:             int
    calDoF:           list[list[int]]
    
    fairleadPos_init: list[list[float]]
    anchorPos_init:   list[list[float]]
    nAnchorLine:      int
    anchorLinePair:   list[list[int]]
    nSharedLine:      int
    sharedLinePair:   list[list[int]]

    bodPos_init:         list[list[float]]
    bodFairleadIdx:      list[list[int]]
    bodAlineSlave:       list[list[int]]
    bodSlineSlave:       list[list[list[int]]]

    #floatBody:        list[FloatBody]

    def __post_init__(self):
        # ndarray-ify lists
        self.bodPos_init = np.array(self.bodPos_init)
        self.anchorPos_init = np.array(self.anchorPos_init)
        self.fairleadPos_init = np.array(self.fairleadPos_init)
        
        if len(self.calDoF) != self.nbod:
            raise ValueError("calDoF must have the same length as nbod")
        
        if self.bodPos_init.shape != (3,self.nbod):
            raise ValueError("bodPos_init must be a 3xnbod matrix")
        if self.anchorPos_init.shape[0] != 3:
            raise ValueError("anchorPos_init must be a 3xNanchor matrix")
        if self.fairleadPos_init.shape[0] != 3:
            raise ValueError("fairleadPos_init must be a 3xNfairlead matrix")
        
        if self.nAnchorLine != len(self.anchorLinePair):
            raise ValueError("nAnchorLine must be equal to the length of anchorLinePair")
        if self.nSharedLine != len(self.sharedLinePair):
            raise ValueError("nSharedLine must be equal to the length of sharedLinePair")
        
        print("Have instanced the json dict --> Offsys dataclass")


@dataclass
class ElSys:
    nbod:                     int          # number of bodies
    nNodes4nbod:              int          # number of nodes per body
    nNodesPerBod:             list[int]   # number of nodes per body

    DoF_Tran:                 list[int]   # translational DoFs for each body
    DoF_Rot:                  list[int]   # rotational DoFs for each body
    bod2DoF_Tran:             list[list[int]]   # ith body to its translational DoFs
    bod2DoF_Rot:              list[list[int]]   # ith body to its rotational DoFs
    
    Index_cylType:            list[int]   # index of cylindrical elements
    Index_netType:            list[int]   # index of net elements

    Els2bod:                  list[int]   # ith element to its slave body
    bodPos_globInit:          list[float]   # initial global position of each body

    attachNodePos_globInit:   list[list[float]]   # initial global position of each attach node
    attachNodePos_loc:        list[list[float]]   # local position of each attach node
    attachNodeCd:             list[float]   # drag coefficient of each attach node
    attachNodeCl:             list[float]   # lift coefficient of each attach node
    attachNodeVec:            list[list[float]]   # vector of each attach node
    attachNodeArea:           list[list[float]]   # area of each attach node
    




if __name__ == "__main__":
    # ----------------------------------------------------------------
    # Testing conversion of current config
    print("-"*70)
    print(" "*20 + "< testing conversion of current config: >")
    
    currentDict = json.load(open("configsExamples/currentExp.json"))
    current = Current(**currentDict)
    printTypeOfAttrs(current)

    # ----------------------------------------------------------------
    # Testing conversion of current config
    print("-"*70)
    print(" "*20 + "< testing conversion of wave config: >")
    waveDict = json.load(open("configsExamples/irregWaveExp.json"))
    wave = Wave(**waveDict)
    printTypeOfAttrs(wave)

    # ----------------------------------------------------------------
    # Testing conversion of env config
    print("-"*70)
    print(" "*20 + "< testing conversion of env config: >")
    envDict = json.load(open("configsExamples/envExp.json"))
    env = Env.from_dict(envDict)
    printTypeOfAttrs(env)
    printTypeOfAttrs(env.current)
    printTypeOfAttrs(env.wave)
    
  

    # ----------------------------------------------------------------
    # Testing conversion of floatBody config
    print("-"*70)
    print(" "*20 + "< testing conversion of floatBody config: >")
    floatBodyDict = json.load(open("configsExamples/floatBodyExp.json"))
    floatBody = FloatBody(**floatBodyDict)
    printTypeOfAttrs(floatBody)
    vessel = Vessel(**floatBodyDict)
    print("."*50)
    printTypeOfAttrs(vessel) # Inherited from FloatBody

    # -----------------------------------------------------------------------
    # Testing conversion of waveTrans1st config
    print("-"*70)
    print(" "*20 + "< testing conversion of waveTrans1st config: >")
    waveTrans1stDict = json.load(open("configsExamples/waveTran1stExp.json"))
    waveTrans1st = WaveTrans1st(**waveTrans1stDict)
    printTypeOfAttrs(waveTrans1st)
    print(waveTrans1st.Xamp.shape)
    
    # ----------------------------------------------------------------
    # Testing conversion of offSys config
    print("-"*70)
    print(" "*20 + "< testing conversion of offSys config: >")
    offSysDict = json.load(open("configsExamples/sys6CageExp.json"))
    offSys = OffSys(**offSysDict)
    printTypeOfAttrs(offSys)
    print(offSys.bodAlineSlave[0])
    print(offSys.bodSlineSlave[0][1])
    print(offSys.bodFairleadIdx[0])


