"""Tabelas de frequência de letras e n-gramas para inglês e português."""

from __future__ import annotations

from enum import Enum


class Language(str, Enum):
    """Idiomas suportados pelo motor estatístico."""

    EN = "en"
    PT = "pt"


# Frequências relativas padrão de letras (a-z) em texto corrido.
LETTER_FREQUENCIES: dict[Language, dict[str, float]] = {
    Language.EN: {
        "a": 0.08167, "b": 0.01492, "c": 0.02782, "d": 0.04253, "e": 0.12702,
        "f": 0.02228, "g": 0.02015, "h": 0.06094, "i": 0.06966, "j": 0.00153,
        "k": 0.00772, "l": 0.04025, "m": 0.02406, "n": 0.06749, "o": 0.07507,
        "p": 0.01929, "q": 0.00095, "r": 0.05987, "s": 0.06327, "t": 0.09056,
        "u": 0.02758, "v": 0.00978, "w": 0.02360, "x": 0.00150, "y": 0.01974,
        "z": 0.00074,
    },
    Language.PT: {
        "a": 0.14634, "b": 0.01043, "c": 0.03882, "d": 0.04992, "e": 0.12570,
        "f": 0.01023, "g": 0.01303, "h": 0.01281, "i": 0.06186, "j": 0.00397,
        "k": 0.00015, "l": 0.02779, "m": 0.04738, "n": 0.05046, "o": 0.10735,
        "p": 0.02523, "q": 0.01204, "r": 0.06530, "s": 0.07805, "t": 0.04336,
        "u": 0.04634, "v": 0.01667, "w": 0.00037, "x": 0.00253, "y": 0.00006,
        "z": 0.00470,
    },
}

# Trigramas mais frequentes (pesos relativos aproximados) por idioma.
TRIGRAM_COUNTS: dict[Language, dict[str, int]] = {
    Language.EN: {
        "the": 181, "and": 73, "ing": 72, "ion": 42, "tio": 38, "ent": 42,
        "for": 34, "nde": 32, "has": 28, "nce": 27, "edt": 27, "tis": 26,
        "oft": 25, "sth": 25, "men": 25, "hat": 24, "tha": 24, "ere": 23,
        "ate": 22, "his": 22, "all": 21, "ter": 21, "ers": 20, "her": 20,
        "ver": 19, "wit": 19, "thi": 19, "est": 18, "ith": 18, "ati": 18,
        "int": 17, "con": 17, "not": 17, "com": 16, "ess": 16, "res": 16,
        "pro": 16, "rea": 16, "eve": 15, "are": 15, "one": 15, "out": 15,
        "you": 15, "tin": 14, "sta": 14, "our": 14, "hin": 14, "str": 14,
        "per": 13, "ear": 13, "ted": 13, "ons": 13, "ave": 13, "was": 13,
        "uld": 12, "cou": 12, "whi": 12, "hic": 12, "ich": 12, "fro": 12,
        "rom": 12, "wer": 11, "hav": 11, "mor": 11, "ore": 11, "ome": 11,
        "man": 11, "ine": 11, "ble": 10, "ual": 10, "ous": 10, "ive": 10,
        "age": 10, "ang": 10, "art": 10, "ass": 10, "bar": 9, "cal": 9,
        "can": 9, "car": 9, "cha": 9, "che": 9, "day": 9, "der": 9,
        "dis": 9, "end": 9, "ene": 9, "ern": 9, "ese": 9, "eth": 9,
        "han": 9, "hea": 9, "ill": 9, "ind": 9, "ish": 9, "ist": 9,
        "ity": 9, "les": 9, "lin": 9, "mat": 9, "mon": 9, "mos": 9,
        "nat": 9, "nes": 9, "new": 9, "ngh": 9, "nit": 9, "oat": 9,
        "oft": 9, "ord": 9, "ove": 9, "par": 9, "ple": 9, "pre": 9,
        "rat": 9, "rec": 9, "red": 9, "ren": 9, "rep": 9, "rig": 9,
        "ris": 9, "sam": 9, "san": 9, "say": 9, "sec": 9, "see": 9,
        "sen": 9, "ser": 9, "she": 9, "sho": 9, "sin": 9, "son": 9,
        "spa": 9, "spe": 9, "sti": 9, "sto": 9, "sur": 9, "tal": 9,
        "ten": 9, "tha": 24, "tho": 9, "thr": 9, "tim": 9, "tor": 9,
        "tra": 9, "tri": 9, "tur": 9, "und": 9, "uni": 9, "use": 9,
        "way": 9, "whe": 9, "who": 9, "wil": 9, "wor": 9, "yer": 9,
    },
    Language.PT: {
        "que": 165, "ent": 115, "est": 95, "ade": 92, "ara": 88, "com": 84,
        "dos": 80, "nte": 78, "par": 75, "ado": 74, "ção": 72, "cao": 72,
        "oes": 68, "sta": 66, "men": 64, "uma": 62, "por": 60, "das": 58,
        "oes": 56, "res": 54, "con": 54, "ist": 52, "ter": 50, "pro": 49,
        "era": 48, "des": 47, "per": 46, "tra": 45, "ser": 44, "osa": 42,
        "pre": 42, "ria": 41, "mos": 40, "ant": 39, "ida": 38, "ico": 38,
        "ica": 37, "ver": 36, "ess": 36, "sse": 35, "ais": 35, "mas": 34,
        "seu": 34, "sua": 33, "nos": 33, "nas": 32, "ois": 31, "ode": 30,
        "pod": 30, "out": 29, "utr": 29, "tro": 28, "ava": 28, "ndo": 28,
        "and": 27, "ind": 27, "ada": 27, "ido": 26, "dad": 26, "der": 25,
        "dia": 25, "ele": 25, "ela": 25, "ema": 24, "eme": 24, "enc": 24,
        "end": 24, "ens": 24, "ere": 23, "ern": 23, "ers": 23, "esd": 22,
        "esp": 22, "est": 95, "eto": 22, "faz": 21, "for": 21, "ger": 21,
        "gra": 20, "ide": 20, "ina": 20, "inh": 20, "int": 20, "ira": 19,
        "ire": 19, "iss": 19, "ito": 19, "iza": 19, "les": 18, "lha": 18,
        "lho": 18, "mai": 18, "mal": 18, "mar": 18, "mei": 17, "mel": 17,
        "mes": 17, "mil": 17, "min": 17, "mod": 17, "mui": 17, "mun": 17,
        "nao": 40, "nha": 16, "nho": 16, "nov": 16, "num": 16, "obj": 15,
        "obr": 15, "oco": 15, "ola": 15, "ome": 15, "omo": 15, "ond": 15,
        "ont": 15, "ord": 15, "org": 15, "ori": 15, "ort": 15, "oso": 15,
        "pai": 14, "pal": 14, "pas": 14, "pec": 14, "pel": 14, "pen": 14,
        "pes": 14, "pla": 14, "poi": 14, "pos": 14, "pri": 14, "qua": 14,
        "rad": 13, "ral": 13, "ram": 13, "ran": 13, "rar": 13, "rec": 13,
        "reg": 13, "rel": 13, "ren": 13, "rep": 13, "ret": 13, "ric": 13,
        "rio": 13, "roc": 12, "rom": 12, "sal": 12, "san": 12, "sem": 12,
        "sen": 12, "sig": 12, "sim": 12, "sin": 12, "sis": 12, "sob": 12,
        "soc": 12, "sol": 12, "sor": 12, "sub": 12, "sup": 12, "tal": 12,
        "tam": 12, "tar": 12, "tem": 12, "ten": 12, "tes": 12, "tin": 12,
        "tod": 12, "tor": 12, "tos": 12, "tri": 12, "tud": 12, "ual": 12,
        "uer": 12, "uit": 12, "ult": 12, "und": 12, "uni": 12, "ura": 12,
        "uso": 12, "val": 12, "vec": 12, "vel": 12, "ven": 12, "vez": 12,
        "vid": 12, "vir": 12, "vis": 12, "vit": 12, "voc": 12, "vol": 12,
    },
}

# Tetragramas mais frequentes (pesos relativos aproximados) por idioma.
QUADGRAM_COUNTS: dict[Language, dict[str, int]] = {
    Language.EN: {
        "tion": 130, "ther": 100, "that": 95, "ment": 90, "this": 88, "ight": 82,
        "have": 80, "with": 78, "from": 75, "ould": 74, "ting": 72, "here": 70,
        "were": 68, "ions": 66, "ence": 65, "ance": 64, "atio": 62, "ever": 60,
        "more": 58, "what": 56, "when": 55, "your": 54, "will": 53, "some": 52,
        "them": 51, "than": 50, "then": 50, "into": 49, "time": 48, "over": 47,
        "such": 46, "also": 45, "only": 44, "make": 43, "like": 42, "just": 41,
        "know": 40, "take": 39, "come": 38, "good": 37, "work": 36, "year": 35,
        "back": 34, "most": 33, "after": 32, "even": 31, "want": 30, "because": 30,
        "ness": 45, "able": 40, "ight": 82, "ough": 55, "ound": 48, "ated": 44,
        "ters": 42, "sing": 41, "ings": 40, "ring": 39, "king": 38, "ling": 37,
        "whic": 45, "hich": 45, "they": 50, "othe": 52, "thes": 48, "hese": 46,
        "tate": 35, "rate": 36, "late": 34, "date": 32, "line": 36, "mine": 30,
        "cons": 38, "comp": 36, "comm": 34, "cont": 38, "inter": 40, "unde": 34,
        "nder": 42, "pres": 36, "prod": 34, "prog": 30, "form": 36, "part": 36,
        "hand": 32, "land": 30, "sand": 28, "band": 26, "stand": 30, "fact": 32,
        "case": 32, "plan": 28, "area": 30, "high": 32, "long": 34, "down": 32,
    },
    Language.PT: {
        "ment": 140, "ento": 120, "para": 110, "acao": 95, "dade": 92, "ente": 90,
        "esta": 88, "ando": 84, "endo": 80, "indo": 76, "ques": 74, "quer": 72,
        "como": 70, "mais": 68, "pelo": 66, "pela": 64, "isso": 62, "este": 60,
        "essa": 58, "esse": 56, "tudo": 54, "todo": 52, "toda": 50, "muit": 48,
        "uito": 48, "pode": 46, "faze": 45, "azer": 45, "temp": 44, "empo": 44,
        "mund": 42, "undo": 42, "vida": 40, "casa": 38, "agua": 36, "dia ": 34,
        "anos": 38, "ados": 40, "adas": 38, "idos": 36, "idas": 34, "ores": 38,
        "aria": 36, "eria": 36, "iria": 34, "amos": 38, "emos": 36, "imos": 34,
        "isse": 32, "asse": 32, "esse": 56, "inha": 40, "inho": 38, "alha": 30,
        "alho": 30, "elho": 28, "olha": 28, "olho": 28, "cont": 46, "comp": 42,
        "cons": 44, "conf": 34, "conv": 32, "prec": 38, "pres": 40, "prod": 38,
        "prog": 32, "prof": 32, "proj": 30, "prop": 34, "prot": 32, "prov": 32,
        "qual": 38, "quan": 36, "uand": 34, "uant": 34, "sobre": 36, "entre": 38,
        "onde": 36, "dessa": 34, "desse": 34, "neste": 32, "nesta": 32, "nesse": 32,
        "nessa": 32, "aque": 34, "aqui": 36, "cada": 34, "form": 36, "orma": 36,
        "part": 36, "arte": 36, "real": 34, "gera": 34, "eral": 34, "sido": 32,
    },
}
