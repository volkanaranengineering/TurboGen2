try
 verify_envelope;
catch err,disp(getReport(err,'extended'));exit(1);end
exit(0);
