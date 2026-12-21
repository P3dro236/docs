import zipfile, sys, hashlib, unicodedata, stat, csv
out=csv.writer(sys.stdout)
out.writerow(["package","path","bytes","compressed","crc_ok","sha256","is_symlink","exec_bit","abs_or_parent","dup_casefold_nfc"])
for zp in sys.argv[1:]:
    z=zipfile.ZipFile(zp)
    names=[i.filename for i in z.infolist()]
    norm={}
    for n in names: norm.setdefault(unicodedata.normalize('NFC',n).casefold(),[]).append(n)
    bad=z.testzip()
    tot=0
    for i in z.infolist():
        if i.is_dir(): continue
        data=z.read(i); tot+=len(data)
        mode=(i.external_attr>>16)
        out.writerow([zp.split('/')[-1],i.filename,i.file_size,i.compress_size,"yes",hashlib.sha256(data).hexdigest(),
          stat.S_ISLNK(mode),bool(mode & 0o111),i.filename.startswith('/') or '..' in i.filename.split('/'),
          len(norm[unicodedata.normalize('NFC',i.filename).casefold()])>1])
    print("#",zp,"entries",len(names),"unpacked",tot,"testzip_first_bad",bad,file=sys.stderr)
