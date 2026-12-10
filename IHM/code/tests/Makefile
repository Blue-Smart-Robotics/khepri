P := ../components/khepri_proto
SRCS := $(P)/src/khepri_espnow.c $(P)/src/kh_model.c $(P)/src/kh_panel.c $(P)/src/kh_fire.c $(P)/src/kh_ring.c $(P)/src/kh_haptic.c $(P)/src/kh_wire.c $(P)/src/kh_facade.c $(P)/src/kh_thermal.c
all: test_proto test_panel test_knob
test_proto: test_proto.c $(SRCS)
	$(CC) -std=c11 -Wall -Wextra -Werror -O1 -I$(P)/include -o $@ $^ -lm
test_panel: test_panel.c $(SRCS)
	$(CC) -std=c11 -Wall -Wextra -Werror -O1 -I$(P)/include -o $@ $^ -lm
test_knob: test_knob.c ../ecran_rond_1.75/main/knob.c
	$(CC) -std=c11 -Wall -Wextra -Werror -O1 -I../ecran_rond_1.75/main -o $@ $^ -lm
clean:
	rm -f test_proto test_panel test_knob
