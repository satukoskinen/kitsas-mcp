probe:
	$(CXX) $(CXXFLAGS) $(INCPATH) -I/src/kitsas -c /tmp/tests/drafts/probe.cpp -o /tmp/probe.o
	$(LINK) $(LFLAGS) -o /tmp/kitsas $(OBJECTS) /tmp/probe.o $(LIBS)
