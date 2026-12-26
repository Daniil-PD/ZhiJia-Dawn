from light import packet
assert packet(0,'on',0,24)[5:].hex().upper()=='F9084989E4E14027898C155B32218304'
assert packet(1,'on',0,48)[5:].hex().upper()=='F9084913E12B483B7E497D2F3DD2986E3B58D49071E9946A2136'
for v in range(3):
    for op in ('on','off','dim','temp'):
        for seq in range(256):
            data=packet(v,op,50 if op in ('dim','temp') else 0,seq)
            assert len(data)==data[3]+4<=31
print('OK')
