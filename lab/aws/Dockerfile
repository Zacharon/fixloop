# moto 5.2.7.dev0, pinned. Fixes PutBucketLogging for two valid policy forms (see fix_principal.py).
# Remove this image once that is fixed upstream.
FROM motoserver/moto@sha256:9d6a02f85c40484818cece7a5f54cb27ca4a5eabcfe395c8da1462dcd4997219
COPY fix_principal.py /tmp/fix_principal.py
RUN python /tmp/fix_principal.py
