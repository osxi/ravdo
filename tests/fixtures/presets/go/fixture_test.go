package fixture

import "testing"

func TestAnswer(t *testing.T) {
	if Answer() != 42 {
		t.Fatal("unexpected answer")
	}
}
