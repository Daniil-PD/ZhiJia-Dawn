from radio import packet,whiten,checksum
for v in [1,2]:
    for level in [1,2,5,10,20,50,80,100]:
        for tone in range(101):
            seq=(tone*31+level)%256
            frame=packet(v,'white',level,seq,tone)
            assert len(frame)==31
            if v==1:
                raw=whiten(frame[8:],55)
                assert checksum(raw[:-2])==raw
                tx=raw[4:21]
            else:
                raw=whiten(frame[7:],111)
                tx=whiten(raw[:22],211)
            z=[b^tx[16] for b in tx[:16]]
            assert z[9]==168 and z[4]==seq and z[6]==127
            assert z[2]==223 and z[2]^z[12]==73 and z[9]^z[15]==252
            assert z[0]+z[3]==(level*250+50)//100
            assert abs(z[3]-(z[0]+z[3])*tone/100)<=0.50001
print('A8 OK')
